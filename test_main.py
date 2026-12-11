"""Unit tests for the FastAPI application (TP3 continuous integration)."""

import socket
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)


def test_root() -> None:
    """GET / returns the health-check message."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "it works !"}


def test_addition() -> None:
    """GET /addition returns the sum of a and b."""
    response = client.get("/addition", params={"a": 1, "b": 2})
    assert response.status_code == 200
    assert response.json() == {"result a+b =": 3, "developer": "Dev1"}


def test_addition_missing_params() -> None:
    """GET /addition without parameters is rejected by FastAPI."""
    response = client.get("/addition")
    assert response.status_code == 422


def test_soustraction() -> None:
    """GET /soustraction returns the difference a - b."""
    response = client.get("/soustraction", params={"a": 5, "b": 3})
    assert response.status_code == 200
    assert response.json() == {"result a-b =": 2, "developer": "Dev1"}


def test_multiply() -> None:
    """POST /multiply returns the product of the two operands."""
    response = client.post("/multiply", json={"a": 6, "b": 7})
    assert response.status_code == 200
    assert response.json() == {"result a*b =": 42, "developer": "Dev1"}


def test_divide() -> None:
    """POST /divide returns the quotient of the two operands."""
    response = client.post("/divide", json={"a": 10, "b": 4})
    assert response.status_code == 200
    assert response.json() == {"result a/b =": 2.5, "developer": "Dev2"}


def test_divide_by_zero() -> None:
    """POST /divide rejects a zero divisor with HTTP 400."""
    response = client.post("/divide", json={"a": 10, "b": 0})
    assert response.status_code == 400
    assert response.json()["detail"] == "Division by zero is not allowed"


def test_greeting() -> None:
    """GET /greeting returns the message, the host name and the local IP."""
    response = client.get("/greeting", params={"name": "Youssef"})
    body = response.json()
    assert response.status_code == 200
    assert body["message"] == "Hello, Youssef"
    assert body["developer"] == "Dev2"
    assert body["hostname"] == socket.gethostname()
    assert body["IP"]


def test_get_local_ip_fallback() -> None:
    """get_local_ip falls back to 127.0.0.1 when the socket fails."""
    with patch("app.main.socket.socket") as mock_socket:
        mock_socket.return_value.connect.side_effect = OSError
        assert main.get_local_ip() == "127.0.0.1"


def test_remove_item() -> None:
    """DELETE /remove/{id} deletes an existing item."""
    main.ITEMS[3] = {"id": 3, "name": "item-3"}
    response = client.delete("/remove/3")
    assert response.status_code == 200
    assert response.json() == {
        "deleted": {"id": 3, "name": "item-3"},
        "developer": "Dev1",
    }
    assert 3 not in main.ITEMS


def test_remove_missing_item() -> None:
    """DELETE /remove/{id} returns 404 for an unknown item."""
    response = client.delete("/remove/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Item 999 not found"


def test_update_item() -> None:
    """PUT /update/{id} renames an existing item."""
    main.ITEMS[4] = {"id": 4, "name": "item-4"}
    response = client.put("/update/4", json={"name": "renamed"})
    assert response.status_code == 200
    assert response.json() == {
        "updated": {"id": 4, "name": "renamed"},
        "developer": "Dev2",
    }
    assert main.ITEMS[4]["name"] == "renamed"


def test_update_missing_item() -> None:
    """PUT /update/{id} returns 404 for an unknown item."""
    response = client.put("/update/999", json={"name": "x"})
    assert response.status_code == 404
    assert response.json()["detail"] == "Item 999 not found"


def test_secure_with_valid_key() -> None:
    """GET /secure returns 200 when the api-key header is correct."""
    response = client.get("/secure", headers={"api-key": "mysecretkey"})
    assert response.status_code == 200
    assert response.json() == {"message": "access granted", "developer": "Dev2"}


def test_secure_without_key() -> None:
    """GET /secure without header is rejected with HTTP 401."""
    response = client.get("/secure")
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or missing API key"


def test_secure_with_wrong_key() -> None:
    """GET /secure with a wrong key is rejected with HTTP 401."""
    response = client.get("/secure", headers={"api-key": "wrong"})
    assert response.status_code == 401
