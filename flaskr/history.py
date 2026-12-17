"""Edit history of posts: saving and reading previous versions."""

from .db import get_db


def save_version(post_id, new_title, new_body):
    """Copy the current state of a post to the history table.

    Must be called before the post is updated. Nothing is saved if the
    new title and body are the same as the current ones. The caller
    commits, so that the version and the update are stored together.

    :return: ``True`` if a version was saved
    """
    cursor = get_db().execute(
        "INSERT INTO post_history (post_id, title, body)"
        " SELECT id, title, body FROM post"
        " WHERE id = ? AND (title != ? OR body != ?)",
        (post_id, new_title, new_body),
    )
    return cursor.rowcount > 0


def get_versions(post_id):
    """Get all previous versions of one post, most recent first."""
    return (
        get_db()
        .execute(
            "SELECT id, post_id, changed_at, title, body"
            " FROM post_history WHERE post_id = ? ORDER BY id DESC",
            (post_id,),
        )
        .fetchall()
    )


def get_version(post_id, version_id):
    """Get one previous version, or ``None`` if the post has no such
    version. The post id is checked too, so a version can't be opened
    through another post.
    """
    return (
        get_db()
        .execute(
            "SELECT id, post_id, changed_at, title, body"
            " FROM post_history WHERE id = ? AND post_id = ?",
            (version_id, post_id),
        )
        .fetchone()
    )
