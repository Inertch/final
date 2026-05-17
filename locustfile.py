"""
Locust load test for SRE Capstone.

Usage:
  locust -f locustfile.py --host=http://<EXTERNAL_IP> --users=100 --spawn-rate=10

Or headless:
  locust -f locustfile.py --host=http://<EXTERNAL_IP> \
    --users=200 --spawn-rate=20 --run-time=3m --headless --csv=results
"""
from locust import HttpUser, task, between
import random


class EcommerceUser(HttpUser):
    """Simulates a typical e-commerce user browsing and checking orders."""
    wait_time = between(0.5, 2)   # Seconds between requests

    @task(5)
    def browse_home(self):
        """Most common action: hitting the homepage."""
        with self.client.get("/", catch_response=True) as r:
            if r.status_code != 200:
                r.failure(f"Expected 200, got {r.status_code}")

    @task(4)
    def browse_products(self):
        """Browse the products list."""
        with self.client.get("/products", catch_response=True) as r:
            if r.status_code != 200:
                r.failure(f"Products returned {r.status_code}")

    @task(2)
    def check_orders(self):
        """Check order status (lower frequency)."""
        with self.client.get("/orders", catch_response=True) as r:
            if r.status_code != 200:
                r.failure(f"Orders returned {r.status_code}")

    @task(1)
    def health_check(self):
        """Simulate external health check pings."""
        self.client.get("/health")


class HeavyUser(HttpUser):
    """Simulates aggressive API calls — useful for triggering autoscaling."""
    wait_time = between(0.1, 0.5)

    @task
    def hammer_products(self):
        self.client.get("/products")

    @task
    def hammer_orders(self):
        self.client.get("/orders")
