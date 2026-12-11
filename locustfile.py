"""Load test of the DevOps API (TP4) with Locust.

Web UI   : locust -f locustfile.py --host http://localhost:8080   -> http://localhost:8089
Headless : locust -f locustfile.py --host http://localhost:8080 --headless -u 20 -r 5 -t 30s --csv results/run
Docker   : docker compose run --rm locust -f /mnt/locust/locustfile.py --host http://api:8000 \
             --headless -u 20 -r 5 -t 30s
"""
import random

from locust import HttpUser, between, task


class ApiUser(HttpUser):
    """A virtual user: mostly cheap reads, some arithmetic, one protected call."""

    wait_time = between(0.5, 2.0)
    host = "http://localhost:8080"        # --host overrides it

    def on_start(self) -> None:
        """Run once per user: send the key so /secure answers 200 and not 401."""
        self.client.headers.update({"api-key": "mysecretkey"})

    @task(5)
    def read_root(self) -> None:
        """GET / - health check message."""
        self.client.get("/")

    @task(4)
    def addition(self) -> None:
        """GET /addition?a&b."""
        self.client.get(
            "/addition",
            params={"a": random.randint(1, 100), "b": random.randint(1, 100)},
            name="/addition?a&b",          # group every variant in one stats line
        )

    @task(2)
    def soustraction(self) -> None:
        """GET /soustraction?a&b."""
        self.client.get(
            "/soustraction",
            params={"a": random.randint(1, 100), "b": random.randint(1, 100)},
            name="/soustraction?a&b",
        )

    @task(2)
    def multiply(self) -> None:
        """POST /multiply."""
        self.client.post("/multiply", json={"a": 3, "b": 4})

    @task(2)
    def greeting(self) -> None:
        """GET /greeting?name - also exposes the container hostname."""
        self.client.get("/greeting", params={"name": "locust"}, name="/greeting?name")

    @task(1)
    def secure(self) -> None:
        """GET /secure with the api-key header."""
        self.client.get("/secure")
