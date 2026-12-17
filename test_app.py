"""Unit tests for the route optimizer service."""
from fastapi.testclient import TestClient

from app import Location, app, haversine_km, plan_route

client = TestClient(app)

DEPOT = Location(id="depot", lat=0.0, lon=0.0)


def test_healthz():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_distance_to_same_point_is_zero():
    assert haversine_km(DEPOT, DEPOT) == 0


def test_one_degree_of_latitude_is_about_111_km():
    north = Location(id="north", lat=1.0, lon=0.0)
    assert 110 < haversine_km(DEPOT, north) < 112


def test_nearest_stop_is_visited_first():
    far = Location(id="far", lat=0.0, lon=2.0)
    near = Location(id="near", lat=0.0, lon=0.5)
    route = plan_route(DEPOT, [far, near])
    assert route.order == ["near", "far"]


def test_empty_stop_list_returns_empty_route():
    route = plan_route(DEPOT, [])
    assert route.order == []
    assert route.total_distance_km == 0


def test_optimize_endpoint_returns_every_stop():
    payload = {
        "depot": {"id": "depot", "lat": 41.88, "lon": -87.63},
        "stops": [
            {"id": "stop-a", "lat": 41.90, "lon": -87.65},
            {"id": "stop-b", "lat": 41.85, "lon": -87.62},
            {"id": "stop-c", "lat": 41.95, "lon": -87.70},
        ],
    }
    response = client.post("/optimize", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert sorted(body["order"]) == ["stop-a", "stop-b", "stop-c"]
    assert body["total_distance_km"] > 0


def test_invalid_latitude_is_rejected():
    payload = {
        "depot": {"id": "depot", "lat": 120, "lon": 0},
        "stops": [],
    }
    response = client.post("/optimize", json=payload)
    assert response.status_code == 422
