# monitoring/book_metrics.py
from prometheus_client import Counter, Histogram
from prometheus_client import start_http_server
import time

book_requests = Counter("book_requests_total", "Total requests to book endpoints", ["method", "endpoint", "status"])
book_response_time = Histogram("book_response_seconds", "Response time for book endpoints", ["endpoint"])

def record_request(endpoint: str, method: str, status: int, duration: float):
    book_requests.labels(method=method, endpoint=endpoint, status=str(status)).inc()
    book_response_time.labels(endpoint=endpoint).observe(duration)

def start_metrics_server(port: int = 8001):
    start_http_server(port)
    print(f"Prometheus metrics server started on :{port}")
