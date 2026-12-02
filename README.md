# Find hidden holes from surface temperature

An infrared camera watches the front of a composite plate as it heats and cools. Circular holes drilled from the back leave a thinner layer of material in places. A hot spot on the front could be a sign of a hole, or it could be where a lamp shines brightest.

Use three single-lamp recordings to locate the holes and estimate how much material remains over each one. Then predict the surface temperature in four runs with multiple lamps on.

**Plan for about eight hours of work. Submit within 24 hours of receiving the assignment.** Your solution must run on a laptop CPU.

![Temperature rise across the plate with the left lamp on, and average temperature rise over time for each single-lamp run.](docs/calibration.png)

## What to do

1. **Set aside validation data first.** Before preprocessing or fitting, reserve at least 120 consecutive seconds from one calibration run after its initial image. Hold out every grid site in that window. Record the run and time range.
2. **Check the starter.** Trace one calibration reading from its camera frame and pixel to a forecast. The starter predicts temperatures and contains bugs. For each bug you find, reproduce it, explain the cause, fix it, and add a regression test. Do this even if you replace the starter.
3. **Model the heat flow.** Choose a model that can represent changes in thickness. Explain how you handle lamp heating, heat loss, and material properties. Check the model against a known analytical solution. A reduced or analytical model is welcome.
4. **Test the holes you find.** Estimate the center, diameter, and remaining thickness of each hole you can resolve. On the reserved readings, compare your prediction with what happens when you fill a hole in the model. If you cannot resolve any holes, show what your method could detect. Follow the [model and validation checks](docs/experiment.md#model-and-validation-checks) for both steps 3 and 4.
5. **Forecast the four lamp combinations.** After validation, you may refit on all three single-lamp runs. Freeze the fit. Use each run’s lamp schedule and initial image to predict every requested reading with a 90% prediction interval. You may use a separate forecasting method. Compare it with the sum of the single-lamp temperature rises after correcting for lamp timing and initial temperatures.

## What to submit

Send a repository with your code, focused tests, commands to reproduce your results, and the output files listed in the [submission guide](docs/submission.md).

**Include a short write-up in `REPORT.md`.** Aim for two or three pages including figures. Write it for someone who has seen the experiment but has not read your code.

- What did you find? Give your estimates and their uncertainty.
- Why did you choose this model? Explain the equations and assumptions that mattered for your results.
- What evidence supports your conclusions? Show a local temperature trace and a map of prediction errors. Explain what each plot tells you, where the model struggled, and what remains uncertain or unfinished.

## Data and starter code

Use only the supplied files for evidence about this plate. General research, open-source code, material priors, and AI tools are welcome. Do not use extra frames or pixels, target movies, published hole locations or dimensions, masks, or models trained on this specimen. This also applies to information from AI tools. Cite your sources and describe any AI use.

You can work in any language. To try the Python starter, run these commands from the repository root with Python 3.10 or later. The [experiment guide](docs/experiment.md) describes the data files and governing equations.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -e .
python -m thermal_starter --help
```
