"""Validate a lamp-thermography submission against its supplied input directory."""

import argparse
import csv
from pathlib import Path
from zipfile import BadZipFile

import numpy as np


def rows(path, columns):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        header = reader.fieldnames or []
        if len(header) != len(set(header)) or not set(columns.split()) <= set(header):
            raise ValueError(f"{path.name}: expected unique columns including {columns}")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name}:{reader.line_num}: row length differs from header")
            yield row


def check_forecast(path, times, shape, *, intervals=True):
    names = ["temperature_c"]
    if intervals:
        names += ["lower90_c", "upper90_c"]
    with np.load(path, allow_pickle=False) as archive:
        if not {"time_s", *names} <= set(archive.files):
            raise ValueError(f"{path.name}: expected time_s and {', '.join(names)}")
        actual = archive["time_s"]
        if (actual.dtype.kind not in "fiu" or actual.shape != times.shape
                or not np.allclose(actual, times, atol=1e-7, rtol=0)):
            raise ValueError(f"{path.name}: time_s differs from the requested times")
        values = {}
        for key in names:
            field = archive[key]
            if field.shape != shape or field.dtype.kind not in "fiu" or not np.isfinite(field).all():
                raise ValueError(f"{path.name}: {key} must be finite and have shape {shape}")
            values[key] = field
        if intervals and np.any(values["lower90_c"] > values["upper90_c"]):
            raise ValueError(f"{path.name}: reversed temperature interval")
    return values


def check_defects(path):
    names = "x_m y_m diameter_m depth_m depth_lower90_m depth_upper90_m"
    for row in rows(path, names):
        x, y, diameter, depth, lo, hi = (float(row[key]) for key in names.split())
        if not (0 <= x <= .600 and 0 <= y <= .450 and 0 < diameter <= .450):
            raise ValueError(f"{path.name}: center or diameter outside plate dimensions")
        if not (0 <= lo <= depth <= hi <= .051 and depth > 0):
            raise ValueError(f"{path.name}: invalid remaining thickness or depth interval")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("submission", type=Path)
    parser.add_argument("--data", type=Path, default=Path("data"))
    args = parser.parse_args()
    try:
        with np.load(args.data / "grid.npz", allow_pickle=False) as grid:
            ny, nx = len(grid["y_m"]), len(grid["x_m"])
        for run in rows(args.data / "runs.csv", "run_id split"):
            if run["split"] == "prediction":
                filename = run["run_id"] + ".npz"
                with np.load(args.data / filename, allow_pickle=False) as source:
                    times = source["time_s"]
                check_forecast(args.submission / filename, times, (len(times), ny, nx))
        check_defects(args.submission / "defects.csv")
    except (BadZipFile, OSError, KeyError, ValueError, csv.Error) as error:
        parser.exit(1, f"{error}\n")
    print("Submission format passed.")


if __name__ == "__main__":
    main()
