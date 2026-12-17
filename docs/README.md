# Route Optimizer Service

The route optimizer plans the order in which a delivery vehicle visits its
stops. It starts at the depot and repeatedly drives to the nearest unvisited
stop (a nearest-neighbor heuristic), then reports the planned order and the
total distance in kilometers.

## Endpoints

- `GET /healthz` returns `{"status": "ok"}`.
- `POST /optimize` accepts a depot and a list of stops and returns the
  planned visit order and total distance.

## Example request

```json
{
  "depot": {"id": "depot", "lat": 41.88, "lon": -87.63},
  "stops": [
    {"id": "stop-a", "lat": 41.90, "lon": -87.65},
    {"id": "stop-b", "lat": 41.85, "lon": -87.62}
  ]
}
```

All locations in this repository are synthetic.
