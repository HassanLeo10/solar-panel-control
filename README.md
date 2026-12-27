# Keeping a solar panel at its best power: a control project

A solar panel gives its full power at only one voltage, and that voltage moves with the sun and the panel's temperature. This project simulates a controller that finds and holds it, then estimates what that is worth in Lahore.

## How it works

1. **`step1_panel.py`**: a model of a real 200 W panel (Kyocera KC200GT).
2. **`step2_pid.py`**: a PID controller that holds the panel at a chosen voltage through a boost converter.
3. **`step3_mppt.py`**: a "perturb and observe" search that finds the best voltage as clouds pass.
4. **`step4_lahore.py`**: a full year of Lahore sunlight and temperature.

## What I found

**1. The model matches the datasheet:** 200.1 W at 26.3 V. In a hotter panel the best voltage falls, from 26.3 V at 25 °C to 21.5 V at 65 °C.

![Panel curves](1_panel_curves.png)

**2. Each part of the PID controller has a job.**

| Controller | Overshoot | Settling time | Final error |
| --- | --- | --- | --- |
| P only | 0 % | never reaches the target | -1.17 V |
| PI | 32 % | 79 ms | about 0 |
| PID | 0 % | 18 ms | about 0 |

![PID step test](2_pid_step.png)

**3. The search reached 99.9 % of the possible power once it had settled,** and 94.5 % over the whole test, which includes the starting search and two sudden changes in sunlight.

![Tracking](3_mppt.png)

**4. Over 2025 in Lahore, adjusting the voltage gave 4.4 % more energy than holding the panel at 24.0 V.**

| Panel voltage | Energy in 2025 |
| --- | --- |
| Best voltage every hour | 287.6 kWh |
| Fixed at 24.0 V | 275.4 kWh |
| Fixed at 26.3 V (datasheet value) | 205.3 kWh |

Holding the datasheet voltage does far worse, because a panel in the sun runs hotter than the 25 °C used in the datasheet test. I use 24.0 V as the main comparison because it is the fairer one. A better-chosen fixed voltage could narrow the gap further.

![Lahore year](4_lahore_year.png)

## Limits

- This is a simulation. I have not tested it on a real panel or converter.
- The converter is an averaged model with no switching losses, sensor noise or partial shading.
- I chose the converter parts and tuned the PID gains by trial, not by a formal design method.
- Step 4 assumes a flat panel, a simple temperature formula and a perfect search, so it gives an upper limit for the gain.

## How to run it

```
python -m pip install numpy matplotlib pandas
python step1_panel.py
python step2_pid.py
python step3_mppt.py
python step4_lahore.py
```

## Sources

- Panel model: M. G. Villalva, J. R. Gazoli and E. Ruppert Filho, "Comprehensive Approach to Modeling and Simulation of Photovoltaic Arrays", IEEE Transactions on Power Electronics, 24(5), 2009
- Weather: [Open-Meteo](https://open-meteo.com/) historical data

## About

By Hassan Yousaf, B.Sc. Mechanical Engineering, UET Lahore. An AI assistant helped write the code and this page.
