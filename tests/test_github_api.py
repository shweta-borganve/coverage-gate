import io
from email.message import Message
from urllib.error import HTTPError, URLError

import pytest

from src import github_api


class FakeResponse:
    def __init__(self, data):
        self.data = data

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self, size=-1):
        return self.data if size == -1 else self.data[:size]


class FakeOpener:
    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.calls = []

    def open(self, request, timeout):
        self.calls.append((request, timeout))
        outcome = self.outcomes.pop(0)

        if isinstance(outcome, Exception):
            raise outcome

        return outcome


def make_http_error(status, headers=None, body=b""):
    return HTTPError(
        "https://api.github.com/test",
        status,
        "Request failed",
        headers or Message(),
        io.BytesIO(body),
    )


def test_github_request_returns_response_and_sets_headers(monkeypatch):
    opener = FakeOpener([FakeResponse(b'{"ok": true}')])
    monkeypatch.setattr(github_api, "build_opener", lambda *_args: opener)

    result = github_api.github_request(
        "https://api.github.com/test",
        "test-token",
    )

    request, timeout = opener.calls[0]

    assert result == b'{"ok": true}'
    assert request.get_header("Authorization") == "Bearer test-token"
    assert request.get_header("Accept") == "application/vnd.github+json"
    assert request.get_header("X-github-api-version") == "2022-11-28"
    assert timeout == github_api.DEFAULT_TIMEOUT


def test_github_request_retries_temporary_server_error(monkeypatch):
    opener = FakeOpener(
        [
            make_http_error(503),
            FakeResponse(b'{"ok": true}'),
        ]
    )
    delays = []

    monkeypatch.setattr(github_api, "build_opener", lambda *_args: opener)
    monkeypatch.setattr(github_api.time, "sleep", delays.append)

    result = github_api.github_request(
        "https://api.github.com/test",
        "test-token",
    )

    assert result == b'{"ok": true}'
    assert len(opener.calls) == 2
    assert delays == [1]


def test_github_request_stops_after_maximum_attempts(monkeypatch):
    opener = FakeOpener([make_http_error(503) for _ in range(github_api.MAX_ATTEMPTS)])
    delays = []

    monkeypatch.setattr(github_api, "build_opener", lambda *_args: opener)
    monkeypatch.setattr(github_api.time, "sleep", delays.append)

    with pytest.raises(github_api.GitHubAPIError) as error:
        github_api.github_request(
            "https://api.github.com/test",
            "test-token",
        )

    assert error.value.status_code == 503
    assert len(opener.calls) == github_api.MAX_ATTEMPTS
    assert delays == [1, 2]


def test_github_request_retries_primary_rate_limit(monkeypatch):
    headers = Message()
    headers["X-RateLimit-Remaining"] = "0"
    headers["Retry-After"] = "0"

    opener = FakeOpener(
        [
            make_http_error(403, headers),
            FakeResponse(b"success"),
        ]
    )
    delays = []

    monkeypatch.setattr(github_api, "build_opener", lambda *_args: opener)
    monkeypatch.setattr(github_api.time, "sleep", delays.append)

    result = github_api.github_request(
        "https://api.github.com/test",
        "test-token",
    )

    assert result == b"success"
    assert len(opener.calls) == 2
    assert delays == [0]


@pytest.mark.parametrize("status", [403, 429])
def test_github_request_retries_secondary_rate_limit_after_retry_after(
    monkeypatch,
    status,
):
    headers = Message()
    headers["Retry-After"] = "60"
    body = b'{"message": "You have exceeded a secondary rate limit."}'

    opener = FakeOpener(
        [
            make_http_error(status, headers, body),
            FakeResponse(b"success"),
        ]
    )
    delays = []

    monkeypatch.setattr(github_api, "build_opener", lambda *_args: opener)
    monkeypatch.setattr(github_api.time, "sleep", delays.append)

    result = github_api.github_request(
        "https://api.github.com/test",
        "test-token",
    )

    assert result == b"success"
    assert len(opener.calls) == 2
    assert delays == [60]


@pytest.mark.parametrize("status", [403, 429])
def test_github_request_stops_secondary_rate_limit_with_invalid_retry_after(
    monkeypatch,
    status,
):
    headers = Message()
    headers["Retry-After"] = "invalid"
    body = b'{"message": "You have exceeded a secondary rate limit."}'
    opener = FakeOpener([make_http_error(status, headers, body)])
    delays = []

    monkeypatch.setattr(github_api, "build_opener", lambda *_args: opener)
    monkeypatch.setattr(github_api.time, "sleep", delays.append)

    with pytest.raises(
        github_api.GitHubAPIError,
        match="secondary rate limit.*Retry-After",
    ):
        github_api.github_request(
            "https://api.github.com/test",
            "test-token",
        )

    assert len(opener.calls) == 1
    assert delays == []


@pytest.mark.parametrize("status", [403, 429])
def test_github_request_stops_secondary_rate_limit_without_retry_after(
    monkeypatch,
    status,
):
    body = b'{"message": "You have exceeded a secondary rate limit."}'
    opener = FakeOpener([make_http_error(status, body=body)])
    delays = []

    monkeypatch.setattr(github_api, "build_opener", lambda *_args: opener)
    monkeypatch.setattr(github_api.time, "sleep", delays.append)

    with pytest.raises(
        github_api.GitHubAPIError,
        match="secondary rate limit.*Retry-After",
    ) as error:
        github_api.github_request(
            "https://api.github.com/test",
            "test-token",
        )

    assert error.value.status_code == status
    assert len(opener.calls) == 1
    assert delays == []


def test_github_request_reports_authentication_failure(monkeypatch):
    opener = FakeOpener([make_http_error(401)])
    monkeypatch.setattr(github_api, "build_opener", lambda *_args: opener)

    with pytest.raises(
        github_api.GitHubAPIError, match="authentication failed"
    ) as error:
        github_api.github_request(
            "https://api.github.com/test",
            "invalid-token",
        )

    assert error.value.status_code == 401
    assert len(opener.calls) == 1


def test_github_request_reports_permission_failure(monkeypatch):
    opener = FakeOpener([make_http_error(403)])
    monkeypatch.setattr(github_api, "build_opener", lambda *_args: opener)

    with pytest.raises(github_api.GitHubAPIError, match="permission denied") as error:
        github_api.github_request(
            "https://api.github.com/test",
            "test-token",
        )

    assert error.value.status_code == 403


def test_github_request_retries_network_timeout(monkeypatch):
    opener = FakeOpener(
        [
            URLError(TimeoutError("timed out")),
            FakeResponse(b"success"),
        ]
    )
    delays = []

    monkeypatch.setattr(github_api, "build_opener", lambda *_args: opener)
    monkeypatch.setattr(github_api.time, "sleep", delays.append)

    result = github_api.github_request(
        "https://api.github.com/test",
        "test-token",
    )

    assert result == b"success"
    assert len(opener.calls) == 2
    assert delays == [1]


def test_github_request_does_not_retry_post(monkeypatch):
    opener = FakeOpener([make_http_error(503)])
    delays = []

    monkeypatch.setattr(github_api, "build_opener", lambda *_args: opener)
    monkeypatch.setattr(github_api.time, "sleep", delays.append)

    with pytest.raises(github_api.GitHubAPIError) as error:
        github_api.github_request(
            "https://api.github.com/test",
            "test-token",
            method="POST",
            body={"message": "hello"},
        )

    request, _timeout = opener.calls[0]

    assert error.value.status_code == 503
    assert request.get_method() == "POST"
    assert request.data == b'{"message": "hello"}'
    assert len(opener.calls) == 1
    assert delays == []


def test_github_request_rejects_response_over_size_limit(monkeypatch):
    opener = FakeOpener([FakeResponse(b"too large")])
    monkeypatch.setattr(github_api, "build_opener", lambda *_args: opener)

    with pytest.raises(ValueError, match="maximum allowed size"):
        github_api.github_request(
            "https://api.github.com/test",
            "test-token",
            max_response_size=3,
        )
