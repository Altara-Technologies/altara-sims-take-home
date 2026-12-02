# Prepare your submission

Include `REPORT.md` at the root of your repository. The write-up covers the supplied plate. Put the temperature forecasts and hole estimates in `submission/`.

## Temperature forecasts

Read the run names and lamp schedules from `data/runs.csv`. For each row with `split=prediction`, write `submission/<run_id>.npz`. Use numeric NumPy arrays on the supplied grid. Save them without pickled objects.

| Array | Shape | Contents |
| --- | --- | --- |
| `time_s` | `(nt,)` | Requested times, in the supplied order |
| `temperature_c` | `(nt, ny, nx)` | Predicted front-surface temperature in °C |
| `lower90_c`, `upper90_c` | `(nt, ny, nx)` | Lower and upper limits of a 90% prediction interval for each camera reading, in °C |

Each run supplies its initial image. When you report validation errors, use the readings after that image. In your write-up, explain how sensor noise, model error, and lamp timing affect your intervals. Explain any differences between your forecasts and the sum of the single-lamp temperature rises.

## Hole estimates and material properties

Write one row per inferred hole to `submission/defects.csv` with this header.

```csv
x_m,y_m,diameter_m,depth_m,depth_lower90_m,depth_upper90_m
```

Use meters for every column. Give the center in front-view coordinates, with x increasing to the right and y increasing down. Here `depth_m` means **the thickness of material left between the front face and the bottom of the hole**. Give a 90% interval for that estimate within the plate thickness. If you cannot resolve any holes, submit the header alone and explain the result in your write-up.

Include a table of the material and heat-transfer parameters in the write-up. Give units, intervals for fitted values, and sources for fixed values. Explain which properties the readings can distinguish from changes in lamp intensity or hole depth.

## Reproduce the results

Document the environment, input and output paths, seeds, and commands needed to fit the model, estimate holes, simulate one run, generate the forecasts and plots, and run your tests. For a forward simulation, show how to set the material properties, geometry, lamp schedule, grid, and time step.

We’ll also run your code on a simulated plate with the same dimensions and file format. Use the same method and settings, and fit from scratch on each plate’s three calibration runs. Read the split, lamp flags, and switch times from the manifest. Run names, row order, pulse durations, and sample times can change. Once dependencies are installed, the workflow must run offline on CPU.

The starter supports these commands for a full-data run after validation.

```sh
python -m thermal_starter calibrate --data data --output fit.npz
python -m thermal_starter simulate --data data --experiment left --parameters fit.npz --output field.npz
python -m thermal_starter predict --data data --parameters fit.npz --output baseline
```

When your submission is ready, check the output files from the repository root.

```sh
python check_submission.py submission --data data
```
