# Adaptive Traffic Signal Simulator

Traffic phase policies can be compared fairly when each sees the same synthetic arrivals. This queueing simulation evaluates fixed and adaptive signal decisions using repeated seeds.

[![Tests](https://github.com/Ykpern/traffic-signal/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/traffic-signal/actions/workflows/tests.yml)

## Paired trials with the same arrival seed

The fixture runs 120 ticks for seeds 3, 5 and 9. Adaptive policy serves about 19.67 more vehicles on average in the paired experiment, and the conservation check passes. The reported standard error reflects only these three synthetic seeds.

| Measurement | Result | Report field |
| --- | --- | --- |
| Core choice by average queue metric | `"adaptive"` | `best_queue_policy` |
| Core arrival/service accounting | `true` | `conservation` |
| Paired differences and statistical estimates | Object with `served`, `remaining`, `mean_queue` | `engineering_analysis.statistics` |

`ticks` is the simulation duration in discrete steps and `seeds` controls reproducible arrival streams.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `ticks`: integer; `seeds`: array (3 items; integer).

## Change the policy, not the random arrivals

The simulator generates seeded arrivals in two directions, changes phases at fixed intervals and removes served vehicles. The report compares queue and conservation metrics across policies. The paired experiment reruns both policies under each seed and reports mean metric differences and standard errors.

Pairing the two policies under the same seed reduces uncontrolled arrival variation. Queue metrics are simulated effects; the model is not a validated real-world traffic controller.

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

## Interpretation limits

No real road geometry, pedestrian traffic, safety timings or measured demand are used. It is a queue model, not a deployment recommendation.

Further work: Add multiple intersections, measured arrivals and pedestrian constraints.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/traffic-signal.git
cd traffic-signal
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

### Direct domain commands

Compare fixed and adaptive phases for a single 120-tick synthetic run with the core default seed.

```sh
python traffic_simulator.py --ticks 120
```

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`traffic_simulator.py`](traffic_simulator.py) | Run fixed and adaptive phases | `simulate` |
| [`signal_evaluation.py`](signal_evaluation.py) | Queue statistics report (scenario orchestration) | `base_run`, `run` |
| [`signal_statistics.py`](signal_statistics.py) | Compare paired trial differences | `analyze` |

## Follow-up experiment

Change the number of ticks and compare variation across seeds rather than judging one random run.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_signal_statistics.py`](test_signal_statistics.py) checks the sample invariants, including:

```python
self.assertEqual(len(report['paired_trials']), 3)
self.assertTrue(report['statistics'])
```

Core checks: Conservation of vehicles across policies, reproducibility and nonnegative queue values.

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_traffic_simulator.py
python test_signal_evaluation.py
python test_server.py
python test_signal_statistics.py
python test_client.py
python test_batch_runner.py
```
