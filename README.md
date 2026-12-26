# Adaptive Traffic Signal Simulator

Discrete-time simulation of two competing road queues. Compare fixed phase control with adaptive queue-based phase selection using identical random arrivals.

## Run

```sh
python app.py --ticks 120
```

## Test

```sh
python test_app.py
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
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Conservation of vehicles across policies, reproducibility and nonnegative queue values.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add multiple intersections, measured arrivals and pedestrian constraints.
