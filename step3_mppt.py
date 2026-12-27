# STEP 3: Find the best voltage automatically while clouds pass.

import numpy as np
import matplotlib.pyplot as plt
from step1_panel import panel_curve, best_point
from step2_pid import PID, GAINS, converter_step, CONTROL_DT, V_BATTERY

CELL_TEMP = 45          # C, a warm panel
STEP_V = 0.3            # how far each search step moves the voltage (V)
SEARCH_EVERY = 0.03     # wait for the PID to settle between steps (s)
CLOUDS = [(0.0, 900), (1.5, 400), (3.0, 700)]     # (time in s, sun in W/m2)
END = 4.5


def run():
    curves = {sun: panel_curve(sun, CELL_TEMP) for _, sun in CLOUDS}
    best = {sun: best_point(sun, CELL_TEMP)[1] for _, sun in CLOUDS}

    v, target, direction = 30.0, 30.0, -1             # start at a poor voltage
    i_l = np.interp(v, *curves[CLOUDS[0][1]])
    pid = PID(*GAINS["PID"], start_duty=1 - v / V_BATTERY)
    last_power, wait = 0.0, round(SEARCH_EVERY / CONTROL_DT)
    log = []

    for k in range(round(END / CONTROL_DT)):
        t = k * CONTROL_DT
        sun = [s for start, s in CLOUDS if t >= start][-1]
        power = v * np.interp(v, *curves[sun])

        # Perturb and observe: if the last move lost power, turn around
        if k > 0 and k % wait == 0:
            if power < last_power:
                direction = -direction
            last_power = power
            target = min(max(target + direction * STEP_V, 15), 35)

        v, i_l = converter_step(v, i_l, pid.update(target, v), curves[sun])
        log.append((t, v, power, best[sun]))
    return np.array(log)


if __name__ == "__main__":
    t, v, power, best = run().T
    print(f"Whole test:        {power.sum() / best.sum() * 100:.1f} % of the possible energy")
    steady = ((t > 0.75) & (t < 1.5)) | ((t > 2.25) & (t < 3)) | (t > 3.75)
    print(f"Once it has settled: {power[steady].sum() / best[steady].sum() * 100:.1f} %")

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    top.plot(t, best, "k--", lw=1, label="Best possible")
    top.plot(t, power, label="My controller")
    top.set(title="Following the best power as clouds pass", ylabel="Power (W)"); top.legend()
    bottom.plot(t, v, color="tab:green")
    bottom.set(xlabel="Time (s)", ylabel="Panel voltage (V)")
    plt.tight_layout()
    plt.savefig("3_mppt.png", dpi=150)
    print("Saved 3_mppt.png")
