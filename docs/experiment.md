# Experiment and data specification

## Specimen and measurements

Li and colleagues applied seven heating conditions to one glass-fiber-reinforced polymer (GFRP) plate. The plate is 600 mm wide, 450 mm high, and 51 mm thick. A flat-bottom hole opens on the back. Its depth in this assignment is the thickness of solid material remaining above the hole, measured from the front face. The camera sees the front. Heat transfer through that remaining thickness helps distinguish a hole from a change in lamp intensity.

The FLIR A305sc camera recorded 640 × 480 images. The authors report a stored sample rate of 2 Hz, with about 300 s of heating followed by 300 s of cooling. The camera and three fixed halogen lamps were approximately 1 m from the plate. The authors report an average incident flux of 350 W/m² from a single lamp at the selected setting. This average does not specify a spatial flux map. The experiments used each single lamp, all three pairs, and all three lamps together. [Study, sections 2.1–2.2](https://doi.org/10.1016/j.compositesb.2025.113112)

## Model inputs

Heat flows along the plate and through its thickness. A hole changes the distance that heat travels to the rear surface. A starting model for the temperature $T$ is

$$
\rho c_p\,\partial_t T = \nabla\!\cdot(\mathbf K\nabla T).
$$

Here $\rho c_p$ is volumetric heat capacity and $\mathbf K$ is the conductivity tensor.

Let $u_j(t)$ be the 0 or 1 state of lamp $j$ and $q_j(x,y)$ its absorbed heat flux at the front surface in W/m². One possible front-face boundary condition, with outward normal $\mathbf n$, is

$$
-\mathbf n\cdot\mathbf K\nabla T
= h(T-T_a)+\epsilon\sigma_{\mathrm{SB}}(T^4-T_a^4)-\sum_j u_j(t)q_j(x,y).
$$

Here $T_a$ is the ambient temperature, $h$ is the convective heat transfer coefficient, $\epsilon$ is emissivity and $\sigma_{\mathrm{SB}}$ is the Stefan–Boltzmann constant. Use absolute temperatures in the radiation term. Pick a defensible treatment for the rear and lateral boundaries. Each run supplies its first surface image. The interior temperature profile, ambient air history, directional conductivities, and exact absorbed irradiance are unknown. Explain how you estimate or constrain the quantities you need. The published simulations model a separate resin system.

## Model and validation checks

### Reserve a time window before you fit

Choose one single-lamp run. Set aside every grid site's readings for at least 120 consecutive seconds after the initial image. Record the run ID and the start and end times. Keep those readings out of preprocessing, model selection, and fitting. Fix the lamp footprints, geometry, and fitted parameters before you predict this window.

### Check the heat model

- Compare your result with a known analytical solution. Check that the change in stored heat agrees with the heat entering and leaving the plate.
- For a numerical model, vary the grid spacing and time step where they apply. For an analytical model, test the accuracy of your approximations or numerical evaluation. On the same case, measure how the choice changes both runtime and error.
- Report the hardware, elapsed time, and peak memory for calibration and for one forward simulation.

### Test what the measurements tell you about holes

Predict the reserved readings with your fitted geometry. Then fill at least one inferred hole in the model by restoring the full plate thickness there. Repeat the prediction with all other inputs and parameters fixed, including the lamp footprints. Plot local temperature traces and compare the change in error near the hole with the change in a separate region. Explain what this test tells you about uneven heating and what a single-lamp test can establish about a new lamp combination.

Quantify how much the predicted readings change with a different plausible hole depth or set of material properties. State which estimates depend on assumed properties.

If you cannot resolve any holes, report the error on the reserved readings. Estimate the smallest temperature signal you could distinguish from measurement and model error. Test your recovery method on a controlled example with a known hole.

## Files

| File | Contents |
| --- | --- |
| `data/runs.csv` | One row per recording. `split` selects calibration or prediction. The three lamp columns identify which lamps are active from `on_s` to `off_s`. |
| `data/grid.npz` | Increasing one-dimensional coordinates `x_m` and `y_m` in meters. In the front view, x increases right, y increases down, and the origin is the plate’s nominal top-left corner. |
| `data/<run_id>.npz` | `time_s[nt]`, `frame_id[nt]`, `initial_c[ny,nx]`, and zero-based source pixel arrays `row_px[ny,nx]` and `col_px[ny,nx]`. A calibration archive also contains `temperature_c[nt,ny,nx]`. |

The three single-lamp runs are calibration inputs. Each prediction run supplies only its schedule, source coordinates, requested times, and initial image. In the distributed arrays, the first index always identifies time, the second y, and the third x. Sampling times can differ between runs and can be unevenly spaced. Use each supplied time vector.

## Lamp timing

We used every recorded frame in all seven runs to check timing. For this check we sampled every fourth camera row and column. For each run we compared a segmented fit to the mean temperature of 16 disjoint interior patches with a change in slope. The times below mark the first detectable *thermal response*. The published files contain numbered images and supply no timestamp channel or electrical lamp trigger. Elapsed time uses the paper’s nominal 2 Hz sample rate. A response can lag the electrical switch.

| Run | Original frames | First heating response (s) | First cooling response (s) | Heating interval (s) | Recorded cooling after switch (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `left` | 1443 | 5.0 | 305.0 | 300.0 | 416.0 |
| `right` | 1471 | 3.5 | 303.0 | 299.5 | 432.0 |
| `top` | 1442 | 2.5 | 302.5 | 300.0 | 418.0 |
| `left_right` | 1465 | 5.5 | 305.5 | 300.0 | 426.5 |
| `left_top` | 1442 | 3.0 | 303.0 | 300.0 | 417.5 |
| `right_top` | 1442 | 3.5 | 303.5 | 300.0 | 417.0 |
| `all` | 1441 | 4.5 | 304.5 | 300.0 | 415.5 |

Changing patch, fit window, and detector moved the estimates by roughly 0.5–2 s. This measures numerical sensitivity. The electrical switching delay is unknown. Frame 1 is the first recorded frame for the all-lamps run. The other six start at frame 0. For each run, `time_s = (frame_id - first_frame_id) / 2`.

## How the subset was made

We sorted every original movie by numeric frame ID. For each view, we fitted four lines to the plate edges and mapped the nominal 600 × 450 mm rectangle to the camera image. The grid contains 59 columns and 44 rows at 10 mm spacing. The sites are inside the plate. We selected the nearest available pixel on a four-pixel camera lattice and recorded its exact original coordinates. This is an approximate image registration. The camera sampling step alone can shift the selected pixel by two native pixels in each axis.

We kept frame IDs divisible by 10 (normally every 5 s), the first and last frame, and native frames within 2 s of each inferred transition. Each distributed sample is the original camera reading at `Frame<frame_id>[row_px, col_px]`, stored as float32. No artificial noise or replacement temperatures were added. The [source filenames and SHA-256 hashes](recordings.csv) identify the original recordings. The supplied metadata is sufficient to trace a sample. You do not need the original movies.

![Temperature rise across the plate in the left-lamp run and measured heating and cooling curves for the three single-lamp runs.](calibration.png)

The image shows the left-lamp run near the end of heating. The curves are spatial mean temperature changes from each run’s own first frame. The longer cooling tails are present in the source recordings.

## Data credit

The measured arrays and figures derived from them are adapted from Muyao Li, Davide Leonetti, Donatella Zappalá, and H.H. Snijder, *Data for: Infrared-Based Damage Detection in Thick Composites via Transfer Learning on Simulated and Experimental Data*, Mendeley Data v1 (2025). The source is the **GFRP thermal videos** folder. The publisher distributes this dataset under the **Creative Commons Attribution 4.0 International** license. Preserve this credit and identify further changes when redistributing the data. [Dataset](https://doi.org/10.17632/xjf5cmkjm3.1) · [Paper](https://doi.org/10.1016/j.compositesb.2025.113112) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
