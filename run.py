import argparse
import yaml
import pandas as pd
import numpy as np
import logging
import json
import time
import sys
import os

# -------------------------
# Setup logging
# -------------------------
def setup_logging(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

# -------------------------
# Load and validate config
# -------------------------
def load_config(path):
    if not os.path.exists(path):
        raise Exception("Config file not found")

    with open(path, "r") as f:
        config = yaml.safe_load(f)

    required = ["seed", "window", "version"]
    for key in required:
        if key not in config:
            raise Exception(f"Missing config field: {key}")

    return config

# -------------------------
# Load and validate dataset
# -------------------------
def load_data(path):
    if not os.path.exists(path):
        raise Exception("Input file not found")

    try:
        df = pd.read_csv(path, encoding="utf-8")

        # If everything is in ONE column → manually split
        if len(df.columns) == 1:
            single_col = df.columns[0]

            # Split column name into actual headers
            new_cols = single_col.split(",")

            # Split each row
            df = df[single_col].str.split(",", expand=True)

            df.columns = [col.strip().lower() for col in new_cols]

        else:
            df.columns = df.columns.str.strip().str.lower()

    except Exception as e:
        raise Exception(f"Invalid CSV format: {str(e)}")

    if df.empty:
        raise Exception("CSV file is empty")

    if "close" not in df.columns:
        raise Exception(f"Missing required column: close. Found columns: {list(df.columns)}")

    # Convert close to numeric (important!)
    df["close"] = pd.to_numeric(df["close"], errors="coerce")

    return df
# -------------------------
# Main processing
# -------------------------
def process(df, window):
    df["rolling_mean"] = df["close"].rolling(window=window).mean()

    # Generate signal
    df["signal"] = np.where(df["close"] > df["rolling_mean"], 1, 0)

    # Drop NaNs from rolling window
    df = df.dropna()

    return df

# -------------------------
# Write metrics
# -------------------------
def write_metrics(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2)

# -------------------------
# Main
# -------------------------
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)

    args = parser.parse_args()

    setup_logging(args.log_file)
    start_time = time.time()

    try:
        logging.info("Job started")

        # Load config
        config = load_config(args.config)
        seed = config["seed"]
        window = config["window"]
        version = config["version"]

        logging.info(f"Config loaded: seed={seed}, window={window}, version={version}")

        np.random.seed(seed)

        # Load data
        df = load_data(args.input)
        logging.info(f"Rows loaded: {len(df)}")
        logging.info(f"Columns detected: {list(df.columns)}")

        # Process
        logging.info("Computing rolling mean")
        df = process(df, window)

        logging.info("Generating signals")

        # Metrics
        rows_processed = len(df)
        signal_rate = df["signal"].mean()

        latency_ms = int((time.time() - start_time) * 1000)

        metrics = {
            "version": version,
            "rows_processed": rows_processed,
            "metric": "signal_rate",
            "value": round(float(signal_rate), 4),
            "latency_ms": latency_ms,
            "seed": seed,
            "status": "success"
        }

        write_metrics(args.output, metrics)

        logging.info(f"Metrics: {metrics}")
        logging.info("Job completed successfully")

        print(json.dumps(metrics, indent=2))
        sys.exit(0)

    except Exception as e:
        latency_ms = int((time.time() - start_time) * 1000)

        error_metrics = {
            "version": "v1",
            "status": "error",
            "error_message": str(e)
        }

        write_metrics(args.output, error_metrics)

        logging.error(f"Error occurred: {str(e)}")
        print(json.dumps(error_metrics, indent=2))

        sys.exit(1)

if __name__ == "__main__":
    main()