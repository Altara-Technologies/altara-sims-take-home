"""Commands for calibration and temperature prediction."""

import argparse
import csv
from pathlib import Path

import numpy as np

from .solver import calibrate, simulate


def main():
    parser = argparse.ArgumentParser(description="Calibrate and run the plate model.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("calibrate", "simulate", "predict"):
        sub = commands.add_parser(name)
        sub.add_argument("--data", type=Path, default=Path("data"))
        sub.add_argument("--output", type=Path, required=True)
        if name != "calibrate":
            sub.add_argument("--parameters", type=Path, required=True)
        if name == "simulate":
            sub.add_argument("--experiment", required=True)
    args = parser.parse_args()
    with (args.data / "runs.csv").open(newline="") as stream:
        runs = list(csv.DictReader(stream))

    if args.command == "calibrate":
        fit = calibrate(args.data, runs)
        with args.output.open("wb") as out:
            np.savez_compressed(out, **fit)
        return

    if args.command == "simulate":
        selected = [r for r in runs if r["run_id"] == args.experiment]
        if len(selected) != 1:
            parser.error(f"Expected one manifest row for {args.experiment!r}.")
    else:
        selected = [r for r in runs if r["split"] == "prediction"]
        args.output.mkdir(parents=True, exist_ok=True)

    with np.load(args.parameters) as fit, np.load(args.data / "grid.npz") as grid:
        x, y = grid["x_m"], grid["y_m"]
        if not np.array_equal(x, fit["x_m"]) or not np.array_equal(y, fit["y_m"]):
            parser.error("The fitted model and target dataset must use the same grid.")
        for run in selected:
            with np.load(args.data / (run["run_id"] + ".npz")) as record:
                times, initial = record["time_s"], record["initial_c"]
            field = simulate(run, times, initial, fit)
            if args.command == "simulate":
                with args.output.open("wb") as out:
                    np.savez_compressed(
                        out, x_m=x, y_m=y, time_s=times, temperature_c=field
                    )
            else:
                with (args.output / (run["run_id"] + ".npz")).open("wb") as out:
                    np.savez_compressed(out, time_s=times, temperature_c=field)


if __name__ == "__main__":
    main()
