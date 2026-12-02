"""Empirical plate model from single-lamp measurements."""

import numpy as np


LAMPS = ("left", "right", "top")


def calibrate(data, runs):
    """Store the measured response to each single-lamp pulse."""
    with np.load(data / "grid.npz") as grid:
        fit = {"x_m": grid["x_m"], "y_m": grid["y_m"]}

    for run in runs:
        if run["split"] != "calibration":
            continue
        active = [lamp for lamp in LAMPS if int(run[lamp])]
        if len(active) != 1:
            raise ValueError(f"Expected one lamp in calibration run {run['run_id']}.")
        lamp = active[0]
        if lamp + "_rise_c" in fit:
            raise ValueError(f"Found two calibration runs for the {lamp} lamp.")
        with np.load(data / (run["run_id"] + ".npz")) as record:
            fit[lamp + "_time_s"] = record["time_s"] - float(run["on_s"])
            fit[lamp + "_rise_c"] = record["temperature_c"] - np.mean(
                record["initial_c"]
            )
        fit[lamp + "_duration_s"] = float(run["off_s"]) - float(run["on_s"])

    if any(lamp + "_rise_c" not in fit for lamp in LAMPS):
        raise ValueError("Calibration needs one run for each lamp.")
    return fit


def sample_response(elapsed, time, rise):
    """Interpolate one pulse response. Hold its final image beyond the measured times."""
    query = np.clip(elapsed, time[0], time[-1])
    index = np.clip(np.searchsorted(time, query, side="right") - 1, 0, len(time) - 2)
    frame_period = np.median(np.diff(time))
    weight = np.clip((query - time[index]) / frame_period, 0, 1)
    sampled = (1 - weight[:, None, None]) * rise[index] + weight[:, None, None] * rise[
        index + 1
    ]
    sampled[elapsed <= 0] = 0
    return sampled


def simulate(run, times, initial, fit):
    """Sum isolated lamp responses on the target run's clock and initial image."""
    field = np.broadcast_to(initial, (len(times), *initial.shape)).astype(
        np.float32, copy=True
    )
    start = float(run["on_s"])
    stop = float(run["off_s"])
    if stop <= start:
        raise ValueError("The lamp switch-off time must follow switch-on.")
    for lamp in LAMPS:
        if not int(run[lamp]):
            continue
        time = fit[lamp + "_time_s"]
        rise = fit[lamp + "_rise_c"]
        duration = float(fit[lamp + "_duration_s"])
        if duration <= 0 or len(time) < 2 or np.any(np.diff(time) <= 0):
            raise ValueError(f"Invalid calibration pulse or sample times for {lamp}.")

        if np.isclose(stop - start, duration, rtol=0, atol=1e-8):
            field += sample_response(times - start, time, rise)
            continue
        # A chain of equal pulses gives the response to a step. Subtract a second
        # step at switch-off to recover the response to the requested pulse length.
        for switch, sign in ((start, 1), (stop, -1)):
            elapsed = times - switch
            while elapsed[-1] > 0:
                field += sign * sample_response(elapsed, time, rise)
                elapsed = elapsed - duration
    return field
