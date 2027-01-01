import pytest

from app import models


@pytest.fixture()
def test_vote(test_posts, test_user, session):
    new_vote = models.Vote(post_id=test_posts[3].id, user_id=test_user.id)
    session.add(new_vote)
    session.commit()
    return new_vote


def test_vote_on_post(authorized_client, test_posts):
    post_id = test_posts[0].id
    vote_data = {"post_id": post_id, "dir": 1}
    response = authorized_client.post("/vote/", json=vote_data)
    assert response.status_code == 201


def test_vote_on_post_twice(authorized_client, test_posts, test_vote):
    # test_vote was already cast on test_posts[3] by test_user, so voting again by the same user should fail
    # Althouth test_vote is not used by code, it still needs to be in param to
    # ensure the test_vote executes before this test runs
    post_id = test_posts[3].id
    vote_data = {"post_id": post_id, "dir": 1}
    response = authorized_client.post("/vote/", json=vote_data)
    assert response.status_code == 409  # Assuming 409 Conflict for duplicate vote


def test_delete_vote(authorized_client, test_posts, test_vote):
    post_id = test_posts[3].id
    vote_data = {"post_id": post_id, "dir": 0}
    response = authorized_client.post("/vote/", json=vote_data)
    assert response.status_code == 201


def test_delete_vote_nonexistent(authorized_client, test_posts):
    # did not put test_vote in the parameters, meaning no vote exists for this post by the test user
    post_id = test_posts[3].id
    vote_data = {"post_id": post_id, "dir": 0}
    response = authorized_client.post("/vote/", json=vote_data)
    assert response.status_code == 404


def test_vote_post_nonexistent(authorized_client, test_posts):
    post_id = 9999
    vote_data = {"post_id": post_id, "dir": 1}
    response = authorized_client.post("/vote/", json=vote_data)
    assert response.status_code == 404


def test_unauthorized_user_vote_post(client, test_posts):
    post_id = test_posts[3].id
    vote_data = {"post_id": post_id, "dir": 1}
    response = client.post("/vote/", json=vote_data)
    assert response.status_code == 401
