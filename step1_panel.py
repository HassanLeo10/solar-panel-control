# STEP 1: How much power does a solar panel give at each voltage?

import numpy as np
import matplotlib.pyplot as plt

# Datasheet values of a real 200 W panel (Kyocera KC200GT)
ISC, VOC = 8.21, 32.9        # short-circuit current (A), open-circuit voltage (V)
KI, KV = 0.0032, -0.1230     # change of ISC and VOC per degree C
CELLS = 54                   # cells in series

# Model values published for this panel by Villalva et al. (2009)
RS, RP, A = 0.221, 415.405, 1.3


def panel_curve(sun, cell_temp, points=400):
    """Return voltage and current arrays. sun is in W/m2, cell_temp in C."""
    kelvin = cell_temp + 273.15
    vt = 1.380649e-23 * kelvin * CELLS / 1.602177e-19   # thermal voltage
    dt = cell_temp - 25

    i_sun = (ISC * (RP + RS) / RP + KI * dt) * sun / 1000        # current made by sunlight
    i_dark = (ISC + KI * dt) / (np.exp((VOC + KV * dt) / (A * vt)) - 1)

    # x is the voltage inside the panel (V + RS * I). Using it avoids iteration.
    x = np.linspace(0, VOC + 5, 4000)
    current = i_sun - i_dark * (np.exp(x / (A * vt)) - 1) - x / RP
    voltage = x - RS * current

    v = np.linspace(0, np.interp(0, -current, voltage), points)
    return v, np.interp(v, voltage, current)


def best_point(sun, cell_temp):
    """Return the voltage and power at the maximum power point."""
    v, i = panel_curve(sun, cell_temp, points=4000)
    k = np.argmax(v * i)
    return v[k], v[k] * i[k]


if __name__ == "__main__":
    v, p = best_point(1000, 25)
    print(f"Model:     {p:.1f} W at {v:.1f} V")
    print("Datasheet: 200.1 W at 26.3 V")

    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)
    for sun in [1000, 800, 600, 400, 200]:
        v, i = panel_curve(sun, 25)
        left.plot(v, v * i, label=f"{sun} W/m2")
        left.plot(*best_point(sun, 25), "ko", ms=5)
    for temp in [10, 25, 45, 65]:
        v, i = panel_curve(1000, temp)
        right.plot(v, v * i, label=f"{temp} C")
        right.plot(*best_point(1000, temp), "ko", ms=5)
        print(f"Cell at {temp} C: best voltage {best_point(1000, temp)[0]:.1f} V")
    left.set(title="More sun, more power", xlabel="Panel voltage (V)", ylabel="Power (W)")
    right.set(title="A hotter panel needs a lower voltage", xlabel="Panel voltage (V)")
    left.legend(); right.legend()
    plt.tight_layout()
    plt.savefig("1_panel_curves.png", dpi=150)
    print("Saved 1_panel_curves.png")
