"""Route optimizer service for delivery planning.

Orders delivery stops with a nearest-neighbor heuristic. All data is
synthetic.
"""
import math
from typing import List

from fastapi import FastAPI
from pydantic import BaseModel, Field

EARTH_RADIUS_KM = 6371.0

app = FastAPI(title="Route Optimizer API", version="2.1.0")


class Location(BaseModel):
    id: str
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)


class RouteRequest(BaseModel):
    depot: Location
    stops: List[Location] = Field(max_length=200)


class RouteResponse(BaseModel):
    order: List[str]
    total_distance_km: float


def haversine_km(a: Location, b: Location) -> float:
    """Return the great-circle distance between two points in km."""
    lat1, lon1 = math.radians(a.lat), math.radians(a.lon)
    lat2, lon2 = math.radians(b.lat), math.radians(b.lon)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(h))


def plan_route(depot: Location, stops: List[Location]) -> RouteResponse:
    """Visit the nearest unvisited stop until every stop is visited."""
    remaining = list(stops)
    current = depot
    order: List[str] = []
    total = 0.0
    while remaining:
        nearest = min(remaining, key=lambda s: haversine_km(current, s))
        total += haversine_km(current, nearest)
        order.append(nearest.id)
        remaining.remove(nearest)
        current = nearest
    return RouteResponse(order=order, total_distance_km=round(total, 2))


@app.get("/healthz")
def healthz() -> dict:
    """Readiness check."""
    return {"status": "ok"}


@app.post("/optimize", response_model=RouteResponse)
def optimize(request: RouteRequest) -> RouteResponse:
    """Return the planned visit order for one vehicle."""
    return plan_route(request.depot, request.stops)
