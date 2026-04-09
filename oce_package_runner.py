#!/usr/bin/env python3
"""
OCE PACKAGE RUNNER (FULL VERSION)

Features:
- Accepts ANY input file (CSV, Excel, JSON, etc.)
- Auto-converts to clean CSV
- Encodes into OCE
- Performs demo updates
- Decodes back to CSV
- Generates report

Usage:
    python oce_package_runner.py encode raw/myfile.xlsx
    python oce_package_runner.py decode output/myfile_encoded.oce
"""

import csv
import time
import random
from pathlib import Path
import math
import argparse
import pandas as pd
import json
from datetime import datetime

# -------------------- PATHS --------------------
ROOT = Path.cwd()
RAW_DIR = ROOT / "raw"
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "output"
RESULTS_DIR = ROOT / "results"

for d in [RAW_DIR, DATA_DIR, OUTPUT_DIR, RESULTS_DIR]:
    d.mkdir(exist_ok=True)

TIMESTAMP = datetime.now().strftime("%Y%m%d_%H%M%S")

# -------------------- PREP (AUTO CSV CONVERSION) --------------------
def sanitize_df(df):
    df = df.fillna("NA").astype(str)
    df = df.apply(lambda col: col.map(lambda x: x.strip() if isinstance(x, str) else x))
    return df

def save_df(df, base_name):
    out = DATA_DIR / f"{base_name}_{TIMESTAMP}.csv"
    df.to_csv(out, index=False, quoting=csv.QUOTE_NONNUMERIC)
    print(f"Prepared CSV: {out}")
    return out

def process_file(file_path: Path):
    suffix = file_path.suffix.lower()
    base_name = file_path.stem

    print(f"Preparing input: {file_path.name}")

    try:
        if suffix in [".csv", ".txt", ".tsv"]:
            df = pd.read_csv(file_path, sep=None, engine="python")
            return save_df(sanitize_df(df), base_name)

        elif suffix in [".xls", ".xlsx"]:
            df = pd.read_excel(file_path)
            return save_df(sanitize_df(df), base_name)

        elif suffix == ".json":
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            df = pd.json_normalize(data)
            return save_df(sanitize_df(df), base_name)

        else:
            raise ValueError(f"Unsupported file type: {suffix}")

    except Exception as e:
        print(f"Prep failed: {e}")
        return None

def normalize_input(path: Path):
    if path.suffix.lower() == ".csv":
        return path
    return process_file(path)

# -------------------- PRIME FUNCTIONS --------------------
def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(math.sqrt(n)) + 1):
        if n % i == 0:
            return False
    return True

def next_prime(n):
    p = n + 1
    while not is_prime(p):
        p += 1
    return p

# -------------------- OCE CORE --------------------
def build_dictionaries(csv_path):
    value_maps, reverse_maps = [], []
    rows = 0

    with csv_path.open() as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if i == 0:
                value_maps = [{} for _ in row]
                reverse_maps = [[] for _ in row]
            for j, val in enumerate(row):
                val = val.strip()
                if val not in value_maps[j]:
                    idx = len(value_maps[j])
                    value_maps[j][val] = idx
                    reverse_maps[j].append(val)
            rows += 1

    return value_maps, reverse_maps, rows

def build_schema(value_maps):
    primes = []
    for vmap in value_maps:
        primes.append(next_prime(len(vmap)))
    return primes

def multipliers(primes):
    m = [1]
    for i in range(1, len(primes)):
        m.append(m[i-1] * primes[i-1])
    return m

def encode(csv_path, value_maps, mults):
    encoded = []
    with csv_path.open() as f:
        reader = csv.reader(f)
        for row in reader:
            val = 0
            for i, cell in enumerate(row):
                idx = value_maps[i][cell.strip()]
                val += idx * mults[i]
            encoded.append(val)
    return encoded

def decode_row(e, primes, mults, reverse_maps):
    row = []
    temp = e
    for i, p in enumerate(primes):
        v = temp % p
        temp = temp // p
        row.append(reverse_maps[i][v])
    return row

# -------------------- MAIN --------------------
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["encode", "decode"])
    parser.add_argument("path")
    args = parser.parse_args()

    input_path = Path(args.path)

    # ---------------- ENCODE ----------------
    if args.command == "encode":
        csv_path = normalize_input(input_path)
        if csv_path is None:
            print("Failed to prepare input.")
            return

        print("Encoding...")

        value_maps, reverse_maps, rows = build_dictionaries(csv_path)
        primes = build_schema(value_maps)
        mults = multipliers(primes)

        encoded = encode(csv_path, value_maps, mults)

        out_file = OUTPUT_DIR / f"{csv_path.stem}_encoded.oce"
        with out_file.open("w") as f:
            for e in encoded:
                f.write(str(e) + "\n")

        print(f"OCE saved: {out_file}")

        # demo updates
        print("Applying demo updates...")
        random.seed(42)
        for _ in range(3):
            r = random.randint(0, len(encoded)-1)
            encoded[r] += mults[0]

        # decode preview
        decoded_file = OUTPUT_DIR / f"{csv_path.stem}_decoded.csv"
        with decoded_file.open("w", newline="") as f:
            writer = csv.writer(f)
            for e in encoded:
                writer.writerow(decode_row(e, primes, mults, reverse_maps))

        print(f"Decoded preview: {decoded_file}")

        # report
        report = RESULTS_DIR / f"{csv_path.stem}_report.txt"
        with report.open("w") as r:
            r.write(f"Rows: {rows}\n")
            r.write(f"Input: {csv_path}\n")
            r.write(f"OCE: {out_file}\n")
            r.write(f"Decoded: {decoded_file}\n")

        print(f"Report: {report}")

    # ---------------- DECODE ----------------
    elif args.command == "decode":
        print("Decode not fully implemented yet (needs saved schema).")

if __name__ == "__main__":
    main()