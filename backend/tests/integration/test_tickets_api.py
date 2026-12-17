"""Integration tests for ticket lifecycle and access control."""

import pytest

from enums import UserRole
from tests.conftest import auth_headers, create_user


@pytest.mark.integration
@pytest.mark.asyncio
async def test_client_can_create_ticket_and_see_own(client, client_user):
    create_resp = await client.post(
        "/api/tickets",
        headers=auth_headers(client_user),
        json={"subject": "Login issue", "description": "Cannot sign in"},
    )
    assert create_resp.status_code == 201
    ticket = create_resp.json()
    assert ticket["subject"] == "Login issue"
    assert ticket["status"] == "new"
    assert ticket["client_id"] == client_user.id
    assert ticket["operator_id"] is None

    list_resp = await client.get("/api/tickets", headers=auth_headers(client_user))
    assert list_resp.status_code == 200
    items = list_resp.json()
    assert len(items) == 1
    assert items[0]["id"] == ticket["id"]

    detail_resp = await client.get(f"/api/tickets/{ticket['id']}", headers=auth_headers(client_user))
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert detail["description"] == "Cannot sign in"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_client_cannot_see_foreign_ticket(client, db_session, client_user):
    other_client = await create_user(
        db_session, name="Other", email="other@example.com", role=UserRole.CLIENT
    )
    create_resp = await client.post(
        "/api/tickets",
        headers=auth_headers(other_client),
        json={"subject": "Other issue", "description": "Secret"},
    )
    ticket_id = create_resp.json()["id"]

    resp = await client.get(f"/api/tickets/{ticket_id}", headers=auth_headers(client_user))
    assert resp.status_code == 403


@pytest.mark.integration
@pytest.mark.asyncio
async def test_operator_queue_accept_and_status_flow(client, db_session, client_user, operator_user):
    # client creates ticket
    create_resp = await client.post(
        "/api/tickets",
        headers=auth_headers(client_user),
        json={"subject": "VPN", "description": "VPN is down"},
    )
    ticket_id = create_resp.json()["id"]

    # operator sees it in queue
    queue_resp = await client.get("/api/tickets?status=new", headers=auth_headers(operator_user))
    assert queue_resp.status_code == 200
    assert any(t["id"] == ticket_id for t in queue_resp.json())

    # accept
    accept_resp = await client.post(f"/api/tickets/{ticket_id}/accept", headers=auth_headers(operator_user))
    assert accept_resp.status_code == 200
    accepted = accept_resp.json()
    assert accepted["status"] == "accepted"
    assert accepted["operator_id"] == operator_user.id

    # operator moves to in_progress then resolved
    r1 = await client.patch(
        f"/api/tickets/{ticket_id}/status",
        headers=auth_headers(operator_user),
        json={"status": "in_progress"},
    )
    assert r1.status_code == 200
    assert r1.json()["status"] == "in_progress"

    r2 = await client.patch(
        f"/api/tickets/{ticket_id}/status",
        headers=auth_headers(operator_user),
        json={"status": "resolved"},
    )
    assert r2.status_code == 200
    assert r2.json()["status"] == "resolved"

    # client confirms closure
    close_resp = await client.post(f"/api/tickets/{ticket_id}/close", headers=auth_headers(client_user))
    assert close_resp.status_code == 200
    closed = close_resp.json()
    assert closed["status"] == "closed"
    assert closed["closed_at"] is not None


@pytest.mark.integration
@pytest.mark.asyncio
async def test_invalid_transition_returns_400(client, client_user, operator_user):
    create_resp = await client.post(
        "/api/tickets",
        headers=auth_headers(client_user),
        json={"subject": "Bad flow", "description": "Test"},
    )
    ticket_id = create_resp.json()["id"]
    await client.post(f"/api/tickets/{ticket_id}/accept", headers=auth_headers(operator_user))

    # accepted -> closed is not allowed by transition map
    resp = await client.patch(
        f"/api/tickets/{ticket_id}/status",
        headers=auth_headers(operator_user),
        json={"status": "closed"},
    )
    assert resp.status_code == 400


@pytest.mark.integration
@pytest.mark.asyncio
async def test_history_is_recorded(client, client_user, operator_user):
    create_resp = await client.post(
        "/api/tickets",
        headers=auth_headers(client_user),
        json={"subject": "History", "description": "check history"},
    )
    ticket_id = create_resp.json()["id"]
    await client.post(f"/api/tickets/{ticket_id}/accept", headers=auth_headers(operator_user))

    hist = await client.get(f"/api/tickets/{ticket_id}/history", headers=auth_headers(operator_user))
    assert hist.status_code == 200
    items = hist.json()
    assert len(items) >= 2
    assert items[0]["new_status"] == "new"
    assert any(i["old_status"] == "new" and i["new_status"] == "accepted" for i in items)
