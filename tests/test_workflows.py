import csv
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np


class WorkflowTests(unittest.TestCase):
    def test_calibrate_and_predict_at_the_requested_times(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            x = np.array([0.01, 0.03, 0.05])
            y = np.array([0.01, 0.03])
            np.savez(root / "grid.npz", x_m=x, y_m=y)
            patterns = np.array(
                [
                    [[2, 1, 0], [2, 1, 0]],
                    [[0, 1, 2], [0, 1, 2]],
                    [[1, 1, 1], [0, 0, 0]],
                ]
            )
            train_t = np.arange(7, dtype=float)
            train_rise = np.clip(train_t - 1, 0, 3)
            rows = []
            for i, name in enumerate(("run09", "run02", "run16")):
                ambient = np.full((len(y), len(x)), 15.0 + i)
                active = np.eye(3, dtype=int)[i]
                rows.append((name, "calibration", *active, 1, 4))
                np.savez(
                    root / (name + ".npz"),
                    time_s=train_t,
                    initial_c=ambient,
                    temperature_c=ambient + train_rise[:, None, None] * patterns[i],
                )

            target_t = np.array([0.0, 0.4, 1.5, 3.2, 5.0, 6.0])
            initial = np.array([[20, 21, 23], [20, 22, 22]], dtype=float)
            rows.append(("run04", "prediction", 1, 0, 1, 0.5, 2.5))
            np.savez(root / "run04.npz", time_s=target_t, initial_c=initial)
            with (root / "runs.csv").open("w", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(
                    ["run_id", "split", "left", "right", "top", "on_s", "off_s"]
                )
                writer.writerows(rows)

            cli = [sys.executable, "-m", "thermal_starter"]
            common = ["--data", str(root)]
            fit = root / "fit.npz"
            subprocess.run(cli + ["calibrate", *common, "--output", fit], check=True)
            subprocess.run(
                cli
                + [
                    "simulate",
                    *common,
                    "--parameters",
                    fit,
                    "--experiment",
                    "run02",
                    "--output",
                    root / "field.npz",
                ],
                check=True,
            )
            with np.load(root / "field.npz") as output:
                self.assertEqual(
                    set(output.files), {"time_s", "x_m", "y_m", "temperature_c"}
                )
                np.testing.assert_array_equal(output["x_m"], x)
                np.testing.assert_array_equal(output["y_m"], y)
                with np.load(root / "run02.npz") as measured:
                    np.testing.assert_allclose(
                        output["temperature_c"], measured["temperature_c"]
                    )

            submission = root / "submission"
            subprocess.run(
                cli + ["predict", *common, "--parameters", fit, "--output", submission],
                check=True,
            )
            self.assertEqual([p.name for p in submission.iterdir()], ["run04.npz"])
            with np.load(submission / "run04.npz") as output:
                self.assertEqual(set(output.files), {"time_s", "temperature_c"})
                np.testing.assert_array_equal(output["time_s"], target_t)
                # No heat loss in this fixture. The temperature rise is proportional to duration.
                duration = np.clip(target_t - 0.5, 0, 2)
                expected = initial + duration[:, None, None] * (
                    patterns[0] + patterns[2]
                )
                np.testing.assert_allclose(output["temperature_c"], expected, atol=1e-5)


if __name__ == "__main__":
    unittest.main()
