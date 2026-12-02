# Lab 8 – Data security: starter

This is the reference solution of Lab 7: the microservices application with its tests and its GitHub Actions workflow. Today everything is still plain HTTP, without secrets. The tasks of the lab protect it.

| Path | What it is |
|---|---|
| `gateway/`, `calc/`, `string/`, `history/` | The four services (Flask), each with its `Dockerfile`, on port 5005 inside the Compose network |
| `history-stub/` | Test double of `history`, used by the component tests |
| `compose.yaml` | The whole application; `history` stores `last.json` on a named volume. Only the gateway is published, on `127.0.0.1:5005` |
| `compose.redis.yaml` | Optional: the whole application with `history` on Redis (`db` service). A standalone file |
| `compose.calc.yaml`, `compose.string.yaml` | `calc` (or `string`) with the stub of `history`, in isolation (ports 5001 / 5002 and 5003 / 5004) |
| `tests/bruno/` | Bruno collection: folders `calc`, `calc-stub`, `string`, `string-stub`; environments `calc-component`, `string-component`, `integration` |
| `tests/test_service.py` | Regression tests with `pytest`, through the gateway |
| `locustfile.py` | Load test |
| `.github/workflows/ci.yml` | The workflow: component tests of `calc` and `string`, then the integration tests |
| `INTERNAL_APIS.md` | The contracts between the services |

There is no `secrets/` folder and no script yet: you create them in Task 1.

## Run the application

```
docker compose up --build -d --wait
curl http://localhost:5005/health
docker compose down
```

## Component tests (each service alone, with its stub)

```
docker compose -f compose.calc.yaml up --build -d --wait
docker compose -f compose.string.yaml up --build -d --wait
```

Bruno (open the folder `tests/bruno`, Runner): `calc` + `calc-stub` with environment `calc-component`; `string` + `string-stub` with `string-component`.

```
docker compose -f compose.calc.yaml down
docker compose -f compose.string.yaml down
```

## Integration tests (the whole application)

```
docker compose up --build -d --wait
```

- Bruno: folders `calc` and `string` with environment `integration` (base URL `http://localhost:5005`).
- `python -m pytest -q tests/test_service.py` (needs Docker: the fixture resets the `history` data).

## Load test

```
locust -f locustfile.py --host http://localhost:5005
```

Web UI: `http://localhost:8089`.

## Bruno from the terminal (optional)

```
npm install -g @usebruno/cli
cd tests/bruno
bru run calc calc-stub --env calc-component
bru run string string-stub --env string-component
bru run calc string --env integration
```

Exit code `0` if everything passed, `1` otherwise.

## After Task 1

The URLs above become `https://`, and every client (Bruno, `curl`, `pytest`, Locust) must trust your certificates. Bruno CLI: `--cacert`. The Appendix of the slides has the details.
