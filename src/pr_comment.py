"""Create or update Coverage Gate comments on GitHub pull requests."""

import json
from urllib.parse import quote

from src.github_api import github_request
from src.logger_config import configure_logger

logger = configure_logger(__name__)

COMMENT_MARKER = "<!-- coverage-gate -->"
MAX_COMMENT_PAGES = 10


def _github_request(url, token, method="GET", body=None):
    """Send a request through the shared GitHub API handler."""
    response_data = github_request(
        url,
        token,
        method=method,
        body=body,
    )

    if not response_data:
        return None

    return json.loads(response_data.decode("utf-8"))


def _find_existing_comment(comments_url, token):
    """Find an existing Coverage Gate comment on the pull request."""
    for page in range(1, MAX_COMMENT_PAGES + 1):
        url = f"{comments_url}?per_page=100&page={page}"
        comments = _github_request(url, token)

        if not isinstance(comments, list):
            raise TypeError("Unexpected response while listing PR comments.")

        for comment in comments:
            if COMMENT_MARKER in comment.get("body", ""):
                return comment["id"]

        if len(comments) < 100:
            return None

    logger.warning(
        "[Coverage Gate] PR comment search reached the maximum of %s pages.",
        MAX_COMMENT_PAGES,
    )
    return None


def publish_pr_comment(
    summary,
    token,
    repository,
    pull_number,
    api_url="https://api.github.com",
):
    """Create or update the Coverage Gate comment on a pull request."""
    if not token:
        raise ValueError("GitHub token is required to publish a PR comment.")

    if not repository or "/" not in repository:
        raise ValueError("A valid GitHub repository is required.")

    try:
        pull_number = int(pull_number)
    except (TypeError, ValueError) as error:
        raise ValueError("A valid pull request number is required.") from error

    if pull_number < 1:
        raise ValueError("Pull request number must be greater than zero.")

    encoded_repository = quote(repository, safe="/")
    comments_url = (
        f"{api_url.rstrip('/')}/repos/"
        f"{encoded_repository}/issues/{pull_number}/comments"
    )

    comment_body = f"{COMMENT_MARKER}\n{summary}"

    existing_comment_id = _find_existing_comment(comments_url, token)

    if existing_comment_id is not None:
        comment_url = f"{comments_url}/{existing_comment_id}"

        _github_request(
            comment_url,
            token,
            method="PATCH",
            body={"body": comment_body},
        )

        logger.info("[Coverage Gate] Existing PR comment updated.")
        return "updated"

    _github_request(
        comments_url,
        token,
        method="POST",
        body={"body": comment_body},
    )

    logger.info("[Coverage Gate] New PR comment created.")
    return "created"
