"""
push_csv_to_platform.py — SpiroFlow / SpiroSync bridge script
================================================================
Reads the CSV file produced by export_csv.m (MATLAB simulation) and
pushes it to the SpiroSync platform over HTTP.

CSV row format (no per-sample timestamps — fixed 100 Hz, see
SAMPLE_RATE_HZ on both this script and routers/device_router.py):

    DEVICE_ID, Q1, Q2, ..., QN, FVC, FEV1, PEF, FEV1_FVC_pct, t_transmit

Usage:
    python push_csv_to_platform.py spiroflow_output.csv \
        --server http://127.0.0.1:8000

No login step: the platform identifies the patient/athlete purely from
device_id (the CSV's first field), mirroring how a real ESP32 would
behave -- it only knows its own hardcoded device ID, not a username and
password.

This stands in for the ESP32 firmware, which will eventually do the same
single HTTP call (POST /device/push) directly in C.
================================================================
"""

import argparse
import csv
import sys
from pathlib import Path

import requests

SAMPLE_RATE_HZ = 100   # must match device_router.SAMPLE_RATE_HZ


def parse_csv_row(csv_path: Path) -> dict:
    """
    Parse the single-row CSV exported by export_csv.m into a payload
    dict matching schemas.PushRequest:
        device_id, flows, fvc, fev1, pef, fev1_fvc_ratio, t_transmit_s
    """
    with open(csv_path, newline="") as f:
        rows = list(csv.reader(f))

    if not rows or not rows[0]:
        raise ValueError(f"{csv_path} is empty or malformed")

    fields = rows[0]

    # Layout: DEVICE_ID, Q1..QN, FVC, FEV1, PEF, FEV1_FVC_pct, t_transmit
    # -> 1 device_id field + N flow values + 5 trailing fields
    if len(fields) < 1 + 5:
        raise ValueError(
            f"{csv_path} has only {len(fields)} fields — expected at least "
            f"1 (device_id) + 5 (fvc, fev1, pef, ratio, t_transmit)"
        )

    device_id = fields[0]
    trailing = fields[-5:]
    flow_fields = fields[1:-5]

    if not flow_fields:
        raise ValueError(f"{csv_path} has no flow samples between device_id and trailing parameters")

    try:
        flows = [float(x) for x in flow_fields]
        fvc, fev1, pef, fev1_fvc_ratio, t_transmit_s = (float(x) for x in trailing)
    except ValueError as e:
        raise ValueError(f"Non-numeric field in {csv_path}: {e}")

    return {
        "device_id": device_id,
        "flows": flows,
        "fvc": fvc,
        "fev1": fev1,
        "pef": pef,
        "fev1_fvc_ratio": fev1_fvc_ratio,
        "t_transmit_s": t_transmit_s,
    }


def push_test(server: str, payload: dict) -> dict:
    r = requests.post(
        f"{server}/device/push",
        json=payload,
        timeout=10,
    )
    if r.status_code != 201:
        raise RuntimeError(f"Push failed ({r.status_code}): {r.text}")
    return r.json()


def main():
    parser = argparse.ArgumentParser(description="Push a SpiroFlow MATLAB CSV export to the SpiroSync platform.")
    parser.add_argument("csv_file", type=Path, help="Path to spiroflow_output.csv")
    parser.add_argument("--server", default="http://127.0.0.1:8000", help="Platform base URL")
    args = parser.parse_args()

    if not args.csv_file.exists():
        print(f"Error: {args.csv_file} not found", file=sys.stderr)
        sys.exit(1)

    print(f"Reading {args.csv_file} ...")
    payload = parse_csv_row(args.csv_file)
    n_samples = len(payload["flows"])
    duration_ms = round(n_samples * 1000 / SAMPLE_RATE_HZ)
    print(f"  device_id      : {payload['device_id']}")
    print(f"  samples        : {n_samples}  (~{duration_ms} ms at {SAMPLE_RATE_HZ} Hz)")
    print(f"  FVC / FEV1 / PEF : {payload['fvc']} L / {payload['fev1']} L / {payload['pef']} L/s")
    print(f"  FEV1/FVC       : {payload['fev1_fvc_ratio']}%")
    print(f"  t_transmit_s   : {payload['t_transmit_s']} s")

    print(f"\nPushing test to {args.server} (identified by device_id, no login) ...")
    result = push_test(args.server, payload)
    print(f"  [OK] test #{result['id']} created, recorded_at = {result['recorded_at']}")


if __name__ == "__main__":
    main()
