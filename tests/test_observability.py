"""YOUR tests for the observability layer."""

import json
import logging

from fastapi.testclient import TestClient

from api.main import app
from api.observability import requests_total


client = TestClient(app)


def test_request_id_header_is_set():
    response = client.get("/healthz")

    assert response.status_code == 200
    assert "x-request-id" in response.headers
    assert len(response.headers["x-request-id"]) >= 8


def test_requests_total_counter_increments_after_request():
    before = requests_total.labels(path="/healthz", status="200")._value.get()

    response = client.get("/healthz")

    after = requests_total.labels(path="/healthz", status="200")._value.get()

    assert response.status_code == 200
    assert after == before + 1


def test_structured_log_contains_response_request_id(caplog):
    caplog.set_level(logging.INFO, logger="m11.api")

    response = client.get("/healthz")
    request_id = response.headers["x-request-id"]

    json_logs = []
    for record in caplog.records:
        if record.name != "m11.api":
            continue
        try:
            payload = json.loads(record.getMessage())
        except json.JSONDecodeError:
            continue
        json_logs.append(payload)

    matching = [
        payload
        for payload in json_logs
        if payload.get("request_id") == request_id
    ]

    assert response.status_code == 200
    assert matching
    assert matching[-1]["path"] == "/healthz"
    assert matching[-1]["status"] == 200
    assert "latency_ms" in matching[-1]
