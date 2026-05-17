from flask import Flask, jsonify
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import time, random

app = Flask(__name__)

# ─── Prometheus Metrics (SLIs) ─────────────────────────────────────────────────
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"]
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency",
    ["endpoint"],
    buckets=[0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5]
)
ERROR_COUNT = Counter(
    "http_errors_total",
    "Total HTTP errors",
    ["endpoint"]
)

def track(endpoint):
    """Decorator that records latency and request count."""
    def decorator(fn):
        def wrapper(*args, **kwargs):
            start = time.time()
            try:
                response = fn(*args, **kwargs)
                status = response[1] if isinstance(response, tuple) else 200
                REQUEST_COUNT.labels("GET", endpoint, str(status)).inc()
                return response
            except Exception as e:
                ERROR_COUNT.labels(endpoint).inc()
                REQUEST_COUNT.labels("GET", endpoint, "500").inc()
                raise
            finally:
                REQUEST_LATENCY.labels(endpoint).observe(time.time() - start)
        wrapper.__name__ = fn.__name__
        return wrapper
    return decorator


@app.route("/")
@track("/")
def index():
    return jsonify({"service": "sre-capstone", "status": "ok", "version": "1.0.0"})


@app.route("/health")
def health():
    return jsonify({"status": "healthy"}), 200


@app.route("/ready")
def ready():
    return jsonify({"status": "ready"}), 200


@app.route("/products")
@track("/products")
def products():
    # Simulate variable latency
    time.sleep(random.uniform(0.01, 0.15))
    return jsonify({"products": [
        {"id": 1, "name": "Widget A", "price": 9.99},
        {"id": 2, "name": "Widget B", "price": 19.99},
        {"id": 3, "name": "Widget C", "price": 4.99},
    ]})


@app.route("/orders", methods=["GET"])
@track("/orders")
def orders():
    time.sleep(random.uniform(0.05, 0.3))
    return jsonify({"orders": [
        {"id": "ORD-001", "status": "shipped"},
        {"id": "ORD-002", "status": "processing"},
    ]})


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
