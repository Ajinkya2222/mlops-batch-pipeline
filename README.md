# MLOps Batch Job

## Overview

This project implements a minimal MLOps-style batch pipeline in Python.
It reads OHLCV data, computes a rolling mean on the `close` column, generates a binary signal, and outputs metrics and logs.

---

## How It Works

1. Load config from YAML
2. Validate input data
3. Compute rolling mean on `close`
4. Generate signal:
   signal = 1 if close > rolling_mean else 0
5. Compute metrics and save output

---

## Run Locally

Install dependencies:

```
pip install -r requirements.txt
```

Run:

```
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

---

## Run with Docker

Build:

```
docker build -t mlops-task .
```

Run:

```
docker run --rm mlops-task
```

---

## Example Output (metrics.json)

```
{
  "version": "v1",
  "rows_processed": 9996,
  "metric": "signal_rate",
  "value": 0.4991,
  "latency_ms": 68,
  "seed": 42,
  "status": "success"
}
```

---

## Features

* Deterministic runs using seed
* YAML-based configuration
* Rolling mean + signal generation
* Structured JSON metrics
* Logging for observability
* Dockerized execution

---

## Notes

* First (window - 1) rows produce NaN due to rolling mean and are excluded
* Metrics are always written (success or error)
* No hardcoded paths (CLI-based execution)
