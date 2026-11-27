import json
import pytest
from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_health_check(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "healthy"


def test_html_pages_render(client):
    pages = ["/", "/selection", "/filtering", "/experiments", "/methodology"]
    for page in pages:
        res = client.get(page)
        assert res.status_code == 200
        # Check that Adcker styling tokens are referenced
        assert b"style.css" in res.data
        assert b"Robust Statistics" in res.data


def test_api_list_datasets(client):
    res = client.get("/api/datasets")
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert len(data["datasets"]) >= 2


def test_api_selection_run(client):
    payload = {
        "dataset_id": "uci_air_quality",
        "feature_name": "T",
        "missing_strategy": "drop",
        "is_median": True,
        "algorithms": ["Sort-Select", "Randomized-Select", "Median-of-Medians"],
        "limit": 100,
    }
    res = client.post("/api/selection/run", json=payload)
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert data["agreement"] is True
    assert len(data["results"]) == 3


def test_api_streaming_run(client):
    payload = {
        "dataset_id": "uci_air_quality",
        "feature_name": "T",
        "window_size": 5,
        "fault_type": "impulse",
        "fault_params": {"fault_rate": 0.05, "magnitude_factor": 5.0, "seed": 42},
        "limit": 100,
    }
    res = client.post("/api/stream/run", json=payload)
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert "plot_svg" in data
    assert "<svg" in data["plot_svg"]
    assert data["median_filter"]["metrics"]["mae"] is not None


def test_api_benchmark_fast(client):
    payload = {
        "sizes": [50, 100],
        "distributions": ["random"],
        "algorithms": ["Sort-Select", "Randomized-Select"],
        "repetitions": 2,
    }
    res = client.post("/api/benchmark/run", json=payload)
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert "random" in data["plots_svg"]


def test_api_selection_export_csv(client):
    payload = {
        "results": [
            {"algorithm": "Sort-Select", "value": 15.5, "time_ms": 0.12, "k": 50, "n": 100},
            {"algorithm": "Randomized-Select", "value": 15.5, "time_ms": 0.08, "k": 50, "n": 100},
        ]
    }
    res = client.post("/api/selection/export", json=payload)
    assert res.status_code == 200
    assert res.mimetype == "text/csv"
    assert b"Sort-Select" in res.data
    assert b"Randomized-Select" in res.data
