from datetime import datetime

import pytest

from flaskr.db import get_db


@pytest.fixture
def edit(client, auth):
    """Log in as the author and return a function that edits a post."""
    auth.login()

    def edit(title, body, id=1):
        return client.post(f"/{id}/update", data={"title": title, "body": body})

    return edit


def get_history(app):
    with app.app_context():
        return get_db().execute("SELECT * FROM post_history ORDER BY id").fetchall()


@pytest.mark.parametrize(
    ("title", "body"),
    (("new title", "test\nbody"), ("test title", "new body"), ("new", "new")),
)
def test_previous_values_saved(app, edit, title, body):
    edit(title, body)
    (row,) = get_history(app)
    assert row["post_id"] == 1
    assert row["title"] == "test title"
    assert row["body"] == "test\nbody"
    assert isinstance(row["changed_at"], datetime)


def test_unchanged_not_saved(app, edit):
    response = edit("test title", "test\nbody")
    assert response.headers["Location"] == "/"
    assert get_history(app) == []


def test_invalid_edit_not_saved(app, edit):
    edit("", "new body")
    assert get_history(app) == []


def test_history_page(client, edit):
    assert b"no previous versions" in client.get("/1/history").data
    edit("second title", "second body")
    edit("third title", "third body")

    data = client.get("/1/history").data
    assert b'href="/1/history/1"' in data
    # the most recent version comes first
    assert data.index(b">second title<") < data.index(b">test title<")
    assert b'href="/1/history"' in client.get("/1/update").data


def test_version_page(client, edit):
    edit("second title", "second body")
    data = client.get("/1/history/1").data
    assert b"<h1>test title</h1>" in data
    assert b"test\nbody" in data
    assert b"second body" not in data
    assert client.get("/1/history/2").status_code == 404


def test_version_is_escaped(client, edit):
    edit("<b>title</b>", "<script>alert(1)</script>")
    edit("safe", "safe")
    assert b"<script>" not in client.get("/1/history/2").data
    assert b"<b>" not in client.get("/1/history").data


def test_histories_are_separate(client, edit):
    client.post("/create", data={"title": "other post", "body": "other body"})
    edit("first changed", "first changed")
    edit("other changed", "other changed", id=2)

    first = client.get("/1/history").data
    other = client.get("/2/history").data
    assert b"test title" in first and b"other post" not in first
    assert b"other post" in other and b"test title" not in other
    # a version can't be opened through another post
    assert client.get("/2/history/2").status_code == 200
    assert client.get("/1/history/2").status_code == 404


@pytest.mark.parametrize("path", ("/1/history", "/1/history/1"))
def test_only_author_has_access(client, auth, edit, path):
    edit("new", "new")
    assert client.get(path).status_code == 200

    auth.logout()
    assert client.get(path).headers["Location"] == "/auth/login"

    auth.login("other", "other")
    assert client.get(path).status_code == 403


def test_missing_post(client, auth):
    auth.login()
    assert client.get("/2/history").status_code == 404


def test_history_deleted_with_post(app, client, edit):
    client.post("/create", data={"title": "other post", "body": ""})
    edit("new", "new")
    edit("other new", "new", id=2)
    client.post("/1/delete")
    assert [row["post_id"] for row in get_history(app)] == [2]
