"""Shared, secure and bounded GitHub REST API request handling."""

import json
import math
import time
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

DEFAULT_TIMEOUT = 15
MAX_ATTEMPTS = 3
MAX_RETRY_WAIT_SECONDS = 30
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}
RETRYABLE_METHODS = {"GET", "PATCH"}


class GitHubAPIError(RuntimeError):
    """A GitHub API request failed with a useful diagnostic."""

    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.status_code = status_code


def _origin(url):
    """Return the security origin of a URL."""
    from urllib.parse import urlsplit

    parsed = urlsplit(url)

    return (
        parsed.scheme.lower(),
        (parsed.hostname or "").lower(),
        parsed.port,
    )


class SafeRedirectHandler(HTTPRedirectHandler):
    """Prevent credentials from being forwarded to a different origin."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        redirected_request = super().redirect_request(
            req,
            fp,
            code,
            msg,
            headers,
            newurl,
        )

        if redirected_request is not None and _origin(req.full_url) != _origin(newurl):
            redirected_request.remove_header("Authorization")

        return redirected_request


def _retry_after_wait(headers):
    """Return a valid Retry-After delay, without using fallback delays."""
    retry_after = headers.get("Retry-After")

    if not retry_after:
        return None

    try:
        delay = float(retry_after)
        return max(0, delay) if math.isfinite(delay) else None
    except ValueError:
        try:
            retry_time = parsedate_to_datetime(retry_after)

            if retry_time.tzinfo is None:
                return None

            return max(
                0,
                (retry_time - datetime.now(UTC)).total_seconds(),
            )
        except (TypeError, ValueError, OverflowError):
            return None


def _rate_limit_wait(headers):
    """Return the server-requested retry delay, when available."""
    retry_after = _retry_after_wait(headers)

    if retry_after is not None:
        return retry_after

    reset_time = headers.get("X-RateLimit-Reset")

    if reset_time:
        try:
            return max(0, float(reset_time) - time.time())
        except (TypeError, ValueError):
            pass

    return None


def _is_rate_limited(error, response_body):
    """Identify GitHub primary and secondary rate-limit responses."""
    if error.code == 429:
        return True

    if error.code != 403:
        return False

    if error.headers.get("X-RateLimit-Remaining") == "0":
        return True

    try:
        message = json.loads(response_body.decode("utf-8")).get("message", "")
    except (UnicodeDecodeError, json.JSONDecodeError, AttributeError):
        message = ""

    return "rate limit" in message.lower() or "abuse detection" in message.lower()


def _is_secondary_rate_limited(error, response_body):
    """Identify GitHub secondary rate-limit responses."""
    if error.code not in {403, 429}:
        return False

    try:
        message = json.loads(response_body.decode("utf-8")).get("message", "")
    except (UnicodeDecodeError, json.JSONDecodeError, AttributeError):
        message = ""

    if not isinstance(message, str):
        return False

    message = message.lower()

    return "secondary rate limit" in message or "abuse detection" in message


def _retry_delay(attempt, headers=None):
    """Calculate a bounded retry delay."""
    server_delay = _rate_limit_wait(headers) if headers is not None else None
    delay = server_delay if server_delay is not None else 2 ** (attempt - 1)

    if delay > MAX_RETRY_WAIT_SECONDS:
        return None

    return delay


def github_request(
    url,
    token,
    method="GET",
    body=None,
    max_response_size=None,
):
    """Send a GitHub API request with bounded retries and safe redirects."""
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "Coverage-Gate",
    }

    data = None

    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode("utf-8")

    method = method.upper()
    can_retry = method in RETRYABLE_METHODS

    for attempt in range(1, MAX_ATTEMPTS + 1):
        request = Request(
            url,
            data=data,
            headers=headers,
            method=method,
        )

        opener = build_opener(SafeRedirectHandler())

        try:
            with opener.open(request, timeout=DEFAULT_TIMEOUT) as response:
                if max_response_size is None:
                    response_data = response.read()
                else:
                    response_data = response.read(max_response_size + 1)

            if max_response_size is not None and len(response_data) > max_response_size:
                raise ValueError("GitHub response exceeds the maximum allowed size.")

            return response_data

        except HTTPError as error:
            response_body = error.read(65536)
            secondary_rate_limited = _is_secondary_rate_limited(
                error,
                response_body,
            )
            rate_limited = _is_rate_limited(error, response_body)
            retryable = error.code in RETRYABLE_STATUS_CODES or rate_limited

            if secondary_rate_limited:
                delay = _retry_after_wait(error.headers)

                if delay is None:
                    raise GitHubAPIError(
                        "GitHub secondary rate limit exceeded. "
                        "The response did not include a valid Retry-After "
                        "header. GitHub recommends waiting at least 60 "
                        "seconds before retrying.",
                        status_code=error.code,
                    ) from error

                if not can_retry or attempt == MAX_ATTEMPTS:
                    raise GitHubAPIError(
                        "GitHub secondary rate limit exceeded. "
                        "Automatic retry attempts are unavailable or exhausted.",
                        status_code=error.code,
                    ) from error

                time.sleep(delay)
                continue

            if not can_retry or not retryable or attempt == MAX_ATTEMPTS:
                if error.code == 401:
                    message = (
                        "GitHub authentication failed (HTTP 401). Check the token."
                    )
                elif error.code == 403 and not rate_limited:
                    message = (
                        "GitHub permission denied (HTTP 403). Check token permissions."
                    )
                elif error.code == 404:
                    message = "GitHub resource not found (HTTP 404). Check the repository and resource."
                elif rate_limited:
                    message = "GitHub API rate limit exceeded."
                else:
                    message = f"GitHub API request failed with HTTP {error.code}."

                raise GitHubAPIError(message, status_code=error.code) from error

            delay = _retry_delay(attempt, error.headers if rate_limited else None)

            if delay is None:
                raise GitHubAPIError(
                    "GitHub API requested a retry delay longer than the allowed wait.",
                    status_code=error.code,
                ) from error

            time.sleep(delay)

        except (URLError, TimeoutError) as error:
            if not can_retry or attempt == MAX_ATTEMPTS:
                raise GitHubAPIError(
                    f"GitHub API network request failed: {error}"
                ) from error

            time.sleep(_retry_delay(attempt))

    raise GitHubAPIError("GitHub API request failed after all retry attempts.")
