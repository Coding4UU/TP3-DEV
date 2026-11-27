import socket

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()


class Operands(BaseModel):
    a: float
    b: float

@app.get("/")
def root():
    return {"message": "it works !"}


@app.get("/addition")
def addition(a: float, b: float):
    return {"result a+b =": a + b, "developer": "Dev1"}


@app.post("/multiply")
def multiply(payload: Operands):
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
def greeting(name: str):
    return {
        "message": f"Hello, {name}",
        "developer": "Dev2",
        "hostname": socket.gethostname(),
        "IP": get_local_ip(),
    }
