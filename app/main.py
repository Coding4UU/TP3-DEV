"""FastAPI application for the DevOps TP (collaborative work + continuous integration)."""

import socket

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

app = FastAPI(title="TP3 DevOps API")


class Operands(BaseModel):
    """Pair of numeric operands used by the arithmetic endpoints."""

    a: float
    b: float


class ItemUpdate(BaseModel):
    """Payload used to rename an existing item."""

    name: str


ITEMS: dict[int, dict] = {
    1: {"id": 1, "name": "item-1"},
    2: {"id": 2, "name": "item-2"},
}


@app.get("/")
def read_root() -> dict:
    """Return a health-check message."""
    return {"message": "it works !"}


@app.get("/addition")
def addition(a: float, b: float) -> dict:
    """Return the sum of ``a`` and ``b``."""
    return {"result a+b =": a + b, "developer": "Dev1"}


@app.get("/soustraction")
def soustraction(a: float, b: float) -> dict:
    """Return the difference ``a - b``."""
    return {"result a-b =": a - b, "developer": "Dev1"}


@app.post("/multiply")
def multiply(payload: Operands) -> dict:
    """Return the product of the two operands."""
    return {"result a*b =": payload.a * payload.b, "developer": "Dev1"}


def get_local_ip() -> str:
    """Return the local IP of the interface used to reach the internet."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()


@app.get("/greeting")
def greeting(name: str) -> dict:
    """Return a greeting along with the host name and the local IP."""
    return {
        "message": f"Hello, {name}",
        "developer": "Dev2",
        "hostname": socket.gethostname(),
        "IP": get_local_ip(),
    }


@app.post("/divide")
def divide(payload: Operands) -> dict:
    """Return the quotient of the two operands."""
    if payload.b == 0:
        raise HTTPException(status_code=400, detail="Division by zero is not allowed")
    return {"result a/b =": payload.a / payload.b, "developer": "Dev2"}


@app.delete("/remove/{item_id}")
def remove(item_id: int) -> dict:
    """Delete an item from the in-memory store."""
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    return {"deleted": ITEMS.pop(item_id), "developer": "Dev1"}


@app.put("/update/{item_id}")
def update(item_id: int, payload: ItemUpdate) -> dict:
    """Rename an existing item in the in-memory store."""
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    ITEMS[item_id]["name"] = payload.name
    return {"updated": ITEMS[item_id], "developer": "Dev2"}


@app.get("/secure")
def secure(api_key: str | None = Header(default=None)) -> dict:
    """Return a protected resource.

    The client must send the header ``api-key`` (FastAPI converts the
    underscore of the parameter name into a hyphen in the HTTP header).
    """
    if api_key != "mysecretkey":
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
    return {"message": "access granted", "developer": "Dev2"}
