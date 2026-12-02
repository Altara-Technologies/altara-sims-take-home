import tempfile
import unittest
from pathlib import Path

import numpy as np

from check_submission import check_defects, check_forecast


class SubmissionChecks(unittest.TestCase):
    def test_per_run_times_and_shape(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.npz"
            times = np.array([0., 4., 9.5])
            field = np.ones((3, 2, 4))
            np.savez(path, time_s=times, temperature_c=field, lower90_c=field, upper90_c=field)
            check_forecast(path, times, (3, 2, 4))
            with self.assertRaisesRegex(ValueError, "time_s"):
                check_forecast(path, times + 1., (3, 2, 4))
            with self.assertRaisesRegex(ValueError, "shape"):
                check_forecast(path, times, (3, 4, 2))

    def test_defect_depth_interval(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "defects.csv"
            header = "x_m,y_m,diameter_m,depth_m,depth_lower90_m,depth_upper90_m\n"
            path.write_text(header + "0.30,0.10,.05,.020,.012,.031\n")
            check_defects(path)
            path.write_text(header + "0.30,0.10,.05,.020,.031,.012\n")
            with self.assertRaisesRegex(ValueError, "depth"):
                check_defects(path)
