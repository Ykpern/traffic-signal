# Adaptive Traffic Signal Simulator

[![Tests](https://github.com/Ykpern/traffic-signal/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/traffic-signal/actions/workflows/tests.yml)

Traffic phase policies can be compared fairly when each sees the same synthetic arrivals. This queueing simulation evaluates fixed and adaptive signal decisions using repeated seeds.

## How it works

The simulator generates seeded arrivals in two directions, changes phases at fixed intervals and removes served vehicles. The report compares queue and conservation metrics across policies. The paired experiment reruns both policies under each seed and reports mean metric differences and standard errors.

### Paired traffic policy experiment

Fixed and adaptive phases are compared under the same arrival seeds; paired metric differences summarize the effect in this synthetic model.

```mermaid
flowchart TD
    A["Simulation ticks and reproducible seeds"] --> B["Select next seed"]
    B --> C["Run fixed-phase traffic simulation"]
    B --> D["Run adaptive-phase traffic simulation"]
    C --> E["Served, remaining and mean queue"]
    D --> F["Served, remaining and mean queue"]
    E --> G["Compute adaptive minus fixed deltas"]
    F --> G
    G --> H{"Seeds remain?"}
    H -->|Yes| B
    H -->|No| I["Calculate mean of paired deltas"]
    I --> J{"More than one trial?"}
    J -->|Yes| K["Estimate standard error"]
    J -->|No| L["Use zero standard error in demo"]
    K --> M["Paired statistics report"]
    L --> M
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/traffic-signal.git
cd traffic-signal
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

### Standalone domain tool

Compare fixed and adaptive phases for a single 120-tick synthetic run with the core default seed.

```sh
python traffic_simulator.py --ticks 120
```

## Input and sample results

`ticks` is the simulation duration in discrete steps and `seeds` controls reproducible arrival streams.

| Field | Shape in the fixture |
| --- | --- |
| `ticks` | integer |
| `seeds` | array (3 items; integer) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "ticks": 120,
  "seeds": [
    3,
    5,
    9
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `best_queue_policy` | Core choice by average queue metric | `"adaptive"` |
| `conservation` | Core arrival/service accounting | `true` |
| `engineering_analysis.statistics` | Paired differences and statistical estimates | Object with `served`, `remaining`, `mean_queue` |

The `engineering_analysis` section comes from `signal_statistics.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Change the number of ticks and compare variation across seeds rather than judging one random run.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`traffic_simulator.py`](traffic_simulator.py) | Run fixed and adaptive phases. |
| [`signal_evaluation.py`](signal_evaluation.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`signal_statistics.py`](signal_statistics.py) | Compare paired trial differences. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Conservation of vehicles across policies, reproducibility and nonnegative queue values.

The scenario and `signal_statistics.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_signal_statistics.py`](test_signal_statistics.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(len(report['paired_trials']), 3)
self.assertTrue(report['statistics'])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_traffic_simulator.py
python test_signal_evaluation.py
python test_server.py
python test_signal_statistics.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

No real road geometry, pedestrian traffic, safety timings or measured demand are used. It is a queue model, not a deployment recommendation.

A natural next step would be to add multiple intersections, measured arrivals and pedestrian constraints.
