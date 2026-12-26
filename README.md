# Adaptive Traffic Signal Simulator

Discrete-time simulation of two competing road queues. Compare fixed phase control with adaptive queue-based phase selection using identical random arrivals.

## Run

```sh
python traffic_simulator.py --ticks 120
```

## Test

```sh
python test_traffic_simulator.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Discrete-event traffic simulation

Generate the same seeded arrivals for fixed and adaptive traffic phases, then serve vehicles from the current queue.

## Data contract and behavior

Each tick advances two directional queues; the report gives served count, remaining queue and average queue size.

## Repository structure

| File | Responsibility |
|---|---|
| traffic_simulator.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_traffic_simulator.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Conservation of vehicles across policies, reproducibility and nonnegative queue values.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add multiple intersections, measured arrivals and pedestrian constraints.

## Advanced workflow

Compare fixed and adaptive traffic controls across several reproducible seeds, calculate mean queue and throughput, and rank policies against a defined experiment setup.

The advanced workflow loads a structured scenario, executes the domain-specific pipeline, and returns a reproducible JSON report. It can be run independently of the original demonstration.

```sh
python report_cli.py --input examples/scenario.json --output report.json
python test_signal_evaluation.py
```

### Extended structure

| File | Responsibility |
|---|---|
| `signal_evaluation.py` | Domain-specific workflow and report logic |
| `report_cli.py` | JSON scenario validation, CLI and atomic report writing |
| `examples/scenario.json` | Reproducible input fixture |
| `test_signal_evaluation.py` | Functional behavior, direct execution, CLI integration and malformed input tests |

The scenario data is illustrative and can be changed locally. The original and extended test suites run independently in continuous integration.

## Interactive development workbench

Launch the local HTTP service to edit the scenario and view live execution results in a web interface.

    python server.py --port 8000

Open http://127.0.0.1:8000. The interface loads the sample scenario, validates JSON and invokes the domain-specific workflow through the local API. Results can be exported as JSON. The service binds to loopback and is intended for local development.

### Local API

| Method | Endpoint | Response |
|---|---|---|
| GET | /api/info | Project metadata |
| GET | /api/scenario | Example input |
| POST | /api/run | Workflow execution report |

Integration verification: python test_server.py. The test starts an isolated local HTTP server, loads the frontend and scenario, submits a real workflow request, and checks invalid request handling.

## Modular architecture and engineering analysis

**Multi-seed paired experiment confidence and improvement metrics.** The domain-specific `signal_statistics.py` module operates on the scenario data independently of the original implementation. Its result is included under `engineering_analysis` in every CLI and HTTP report. The analysis is local and uses the synthetic demonstration inputs in `examples/scenario.json`.

| Module | Responsibility |
|---|---|
| `traffic_simulator.py` | Core domain algorithms and models |
| `signal_evaluation.py` | Scenario orchestration and combined report |
| `signal_statistics.py` | Multi-seed paired experiment confidence and improvement metrics |
| `report_cli.py` | Offline command-line execution |
| `server.py` | Local HTTP API and web workbench |
| `client.py` | HTTP client with structured errors and report output |
| `test_traffic_simulator.py`, `test_signal_evaluation.py` | Core and scenario checks |
| `test_signal_statistics.py` | New analysis, report integration and input immutability |
| `test_server.py`, `test_client.py` | Real local HTTP integration tests |

Run the complete scenario offline:

```sh
python report_cli.py --input examples/scenario.json
```

Alternatively, start `python server.py --port 8000` in one terminal and run the client in another:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

Run all tests with `python -m unittest discover` and the individual scripts listed in CI (the original assertion-based checks also run as standalone scripts).

## Concurrent scenario batches

`batch_runner.py` executes a bounded batch of up to 16 scenarios with up to four workers. Results retain input order, each successful scenario has a canonical SHA-256 input fingerprint, and an invalid entry does not abort unrelated entries. Example:

```sh
python batch_runner.py examples/batch.json --workers 2
```

The local HTTP API also accepts `POST /api/batch` with `{"items": [...], "workers": 2}`. Each item has an `id` and a `scenario` object. The client exposes `ScenarioClient.batch(items, workers)`; `test_batch_runner.py` verifies both local execution and live HTTP transport. Inputs and reports are not persisted unless an output is explicitly requested.
