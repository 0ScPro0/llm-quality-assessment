"""Integration tests for ticket chat messages and access rules."""

import pytest

from enums import UserRole
from tests.conftest import auth_headers, create_user


@pytest.mark.integration
@pytest.mark.asyncio
async def test_client_and_operator_can_exchange_messages(client, client_user, operator_user):
    create_resp = await client.post(
        "/api/tickets",
        headers=auth_headers(client_user),
        json={"subject": "Chat", "description": "Hello"},
    )
    ticket_id = create_resp.json()["id"]

    # Operator must accept before posting.
    accept = await client.post(f"/api/tickets/{ticket_id}/accept", headers=auth_headers(operator_user))
    assert accept.status_code == 200

    op_msg = await client.post(
        f"/api/tickets/{ticket_id}/messages",
        headers=auth_headers(operator_user),
        json={"content": "Hi, I am here to help"},
    )
    assert op_msg.status_code == 201
    assert op_msg.json()["sender_id"] == operator_user.id

    client_msg = await client.post(
        f"/api/tickets/{ticket_id}/messages",
        headers=auth_headers(client_user),
        json={"content": "Thanks!"},
    )
    assert client_msg.status_code == 201
    assert client_msg.json()["sender_id"] == client_user.id

    msgs = await client.get(f"/api/tickets/{ticket_id}/messages", headers=auth_headers(client_user))
    assert msgs.status_code == 200
    data = msgs.json()
    # Includes initial description message + 2 new messages.
    assert len(data) == 3
    assert [m["content"] for m in data] == ["Hello", "Hi, I am here to help", "Thanks!"]


@pytest.mark.integration
@pytest.mark.asyncio
async def test_operator_cannot_post_before_accept(client, client_user, operator_user):
    create_resp = await client.post(
        "/api/tickets",
        headers=auth_headers(client_user),
        json={"subject": "Chat", "description": "Hello"},
    )
    ticket_id = create_resp.json()["id"]

    resp = await client.post(
        f"/api/tickets/{ticket_id}/messages",
        headers=auth_headers(operator_user),
        json={"content": "I should not be able to send this yet"},
    )
    assert resp.status_code == 403


@pytest.mark.integration
@pytest.mark.asyncio
async def test_cannot_post_to_closed_ticket(client, client_user, operator_user):
    create_resp = await client.post(
        "/api/tickets",
        headers=auth_headers(client_user),
        json={"subject": "Close chat", "description": "Hello"},
    )
    ticket_id = create_resp.json()["id"]
    await client.post(f"/api/tickets/{ticket_id}/accept", headers=auth_headers(operator_user))
    await client.patch(
        f"/api/tickets/{ticket_id}/status",
        headers=auth_headers(operator_user),
        json={"status": "resolved"},
    )
    await client.post(f"/api/tickets/{ticket_id}/close", headers=auth_headers(client_user))

    resp = await client.post(
        f"/api/tickets/{ticket_id}/messages",
        headers=auth_headers(client_user),
        json={"content": "After close"},
    )
    assert resp.status_code == 400


@pytest.mark.integration
@pytest.mark.asyncio
async def test_foreign_client_cannot_read_messages(client, db_session, client_user):
    other_client = await create_user(
        db_session, name="Other", email="other2@example.com", role=UserRole.CLIENT
    )
    create_resp = await client.post(
        "/api/tickets",
        headers=auth_headers(other_client),
        json={"subject": "Private", "description": "Secret"},
    )
    ticket_id = create_resp.json()["id"]

    resp = await client.get(f"/api/tickets/{ticket_id}/messages", headers=auth_headers(client_user))
    assert resp.status_code == 403
