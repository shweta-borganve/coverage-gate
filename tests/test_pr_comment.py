import json

import pytest

from src import pr_comment


def test_publish_pr_comment_creates_new_comment(monkeypatch):
    requests = []

    def fake_github_request(url, token, method="GET", body=None):
        requests.append((url, token, method, body))

        if method == "GET":
            return json.dumps([]).encode("utf-8")

        return json.dumps({"id": 123}).encode("utf-8")

    monkeypatch.setattr(
        pr_comment,
        "github_request",
        fake_github_request,
    )

    result = pr_comment.publish_pr_comment(
        summary="Coverage: 85%",
        token="test-token",
        repository="owner/repo",
        pull_number=10,
    )

    assert result == "created"
    assert len(requests) == 2

    get_request, post_request = requests

    assert get_request[2] == "GET"
    assert post_request[2] == "POST"
    assert get_request[1] == "test-token"

    body = post_request[3]

    assert pr_comment.COMMENT_MARKER in body["body"]
    assert "Coverage: 85%" in body["body"]


def test_publish_pr_comment_updates_existing_comment(monkeypatch):
    requests = []

    def fake_github_request(url, token, method="GET", body=None):
        requests.append((url, token, method, body))

        if method == "GET":
            comments = [
                {
                    "id": 456,
                    "body": (f"{pr_comment.COMMENT_MARKER}\n" "Old coverage report"),
                }
            ]
            return json.dumps(comments).encode("utf-8")

        return json.dumps({"id": 456}).encode("utf-8")

    monkeypatch.setattr(
        pr_comment,
        "github_request",
        fake_github_request,
    )

    result = pr_comment.publish_pr_comment(
        summary="Coverage: 90%",
        token="test-token",
        repository="owner/repo",
        pull_number=10,
    )

    assert result == "updated"
    assert len(requests) == 2
    assert requests[1][2] == "PATCH"

    body = requests[1][3]

    assert pr_comment.COMMENT_MARKER in body["body"]
    assert "Coverage: 90%" in body["body"]


def test_publish_pr_comment_rejects_missing_token():
    with pytest.raises(ValueError, match="GitHub token is required"):
        pr_comment.publish_pr_comment(
            summary="Coverage: 85%",
            token="",
            repository="owner/repo",
            pull_number=10,
        )


def test_publish_pr_comment_rejects_invalid_repository():
    with pytest.raises(ValueError, match="valid GitHub repository"):
        pr_comment.publish_pr_comment(
            summary="Coverage: 85%",
            token="test-token",
            repository="invalid-repository",
            pull_number=10,
        )


@pytest.mark.parametrize("pull_number", ["invalid", 0, -1])
def test_publish_pr_comment_rejects_invalid_pull_number(pull_number):
    with pytest.raises(ValueError):
        pr_comment.publish_pr_comment(
            summary="Coverage: 85%",
            token="test-token",
            repository="owner/repo",
            pull_number=pull_number,
        )


def test_publish_pr_comment_rejects_unexpected_comments_response(monkeypatch):
    monkeypatch.setattr(
        pr_comment,
        "_github_request",
        lambda *args, **kwargs: {"message": "Not a list"},
    )

    with pytest.raises(TypeError, match="Unexpected response"):
        pr_comment.publish_pr_comment(
            summary="Coverage: 85%",
            token="test-token",
            repository="owner/repo",
            pull_number=10,
        )


def test_find_existing_comment_on_second_page(monkeypatch):
    requested_urls = []

    def fake_request(url, _token):
        requested_urls.append(url)

        if url.endswith("page=1"):
            return [{}] * 100

        return [
            {
                "id": 789,
                "body": pr_comment.COMMENT_MARKER,
            }
        ]

    monkeypatch.setattr(pr_comment, "_github_request", fake_request)

    result = pr_comment._find_existing_comment(
        "https://api.github.com/comments",
        "test-token",
    )

    assert result == 789
    assert len(requested_urls) == 2
    assert "page=2" in requested_urls[1]


def test_find_existing_comment_stops_on_short_page(monkeypatch):
    requested_urls = []

    def fake_request(url, _token):
        requested_urls.append(url)
        return [{}] * 50

    monkeypatch.setattr(pr_comment, "_github_request", fake_request)

    result = pr_comment._find_existing_comment(
        "https://api.github.com/comments",
        "test-token",
    )

    assert result is None
    assert len(requested_urls) == 1


def test_find_existing_comment_respects_maximum_page_limit(monkeypatch, capsys):
    requested_urls = []

    def fake_request(url, _token):
        requested_urls.append(url)
        return [{}] * 100

    monkeypatch.setattr(pr_comment, "_github_request", fake_request)

    result = pr_comment._find_existing_comment(
        "https://api.github.com/comments",
        "test-token",
    )

    assert result is None
    assert len(requested_urls) == pr_comment.MAX_COMMENT_PAGES
    assert f"maximum of {pr_comment.MAX_COMMENT_PAGES} pages" in capsys.readouterr().out
