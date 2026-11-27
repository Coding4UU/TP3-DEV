import socket

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()


class Operands(BaseModel):
    a: float
    b: float


class ItemUpdate(BaseModel):
    name: str


ITEMS: dict[int, dict] = {
    1: {"id": 1, "name": "item-1"},
    2: {"id": 2, "name": "item-2"},
}

@app.get("/")
def root():
    return {"message": "it works !"}


@app.get("/addition")
def addition(a: float, b: float):
    return {"result a+b =": a + b, "developer": "Dev1"}


@app.post("/multiply")
def multiply(payload: Operands):
    return {"result a*b =": payload.a * payload.b, "developer": "Dev1"}


@app.delete("/remove/{item_id}")
def remove(item_id: int):
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    return {"deleted": ITEMS.pop(item_id), "developer": "Dev1"}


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
def greeting(name: str):
    return {
        "message": f"Hello, {name}",
        "developer": "Dev2",
        "hostname": socket.gethostname(),
        "IP": get_local_ip(),
    }


@app.post("/divide")
def divide(payload: Operands):
    if payload.b == 0:
        raise HTTPException(status_code=400, detail="Division by zero is not allowed")
    return {"result a/b =": payload.a / payload.b, "developer": "Dev2"}


@app.put("/update/{item_id}")
def update(item_id: int, payload: ItemUpdate):
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    ITEMS[item_id]["name"] = payload.name
    return {"updated": ITEMS[item_id], "developer": "Dev2"}
