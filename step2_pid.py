# STEP 2: Hold the panel at a chosen voltage with a PID controller.

import numpy as np
import matplotlib.pyplot as plt
from step1_panel import panel_curve

# Boost converter between the panel and a 48 V battery (my design choices)
L = 1e-3            # inductor (H)
C = 1e-3            # capacitor across the panel (F)
V_BATTERY = 48.0    # V
PLANT_DT = 1e-5     # simulation step (s)
CONTROL_DT = 1e-4   # the controller acts every 0.1 ms


class PID:
    """Raising the duty cycle lowers the panel voltage, so error = measured - target."""

    def __init__(self, kp, ki, kd, start_duty):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.integral = start_duty
        self.last_v = None
        self.slope = 0.0

    def update(self, target, v):
        error = v - target
        if self.last_v is None:
            self.last_v = v
        raw_slope = (v - self.last_v) / CONTROL_DT
        self.slope += 0.3 * (raw_slope - self.slope)      # smooth the slope
        self.last_v = v

        new_integral = self.integral + self.ki * error * CONTROL_DT
        duty = self.kp * error + new_integral + self.kd * self.slope
        if 0.02 < duty < 0.95:                            # anti-windup
            self.integral = new_integral
        return min(max(duty, 0.02), 0.95)


def converter_step(v, i_l, duty, curve):
    """Move the converter forward by one control step."""
    for _ in range(round(CONTROL_DT / PLANT_DT)):
        i_panel = np.interp(v, curve[0], curve[1])
        i_l = max(i_l + PLANT_DT * (v - (1 - duty) * V_BATTERY) / L, 0.0)
        v = max(v + PLANT_DT * (i_panel - i_l) / C, 0.0)
    return v, i_l


def step_test(gains, start=24.0, target=26.3, seconds=0.12):
    """Ask for a jump in panel voltage and record what happens."""
    curve = panel_curve(1000, 25)
    v, i_l = start, np.interp(start, *curve)
    pid = PID(*gains, start_duty=1 - start / V_BATTERY)
    times, volts = [], []
    for k in range(round(seconds / CONTROL_DT)):
        goal = target if k * CONTROL_DT >= 0.01 else start
        v, i_l = converter_step(v, i_l, pid.update(goal, v), curve)
        times.append((k + 1) * CONTROL_DT)
        volts.append(v)
    return np.array(times), np.array(volts)


GAINS = {
    "P only": (0.02, 0, 0),
    "PI": (0.02, 6.0, 0),
    "PID": (0.02, 6.0, 4e-5),
}

if __name__ == "__main__":
    start, target = 24.0, 26.3
    plt.figure(figsize=(9, 5))
    for name, gains in GAINS.items():
        t, v = step_test(gains, start, target)
        overshoot = max(0, (v.max() - target) / (target - start) * 100)
        outside = np.where(abs(v - target) > 0.02 * (target - start))[0]
        settled = outside[-1] < len(v) - 2
        settle = f"{(t[outside[-1]] - 0.01) * 1000:.0f} ms" if settled else "never"
        print(f"{name:7s} overshoot {overshoot:5.1f} %   settles: {settle:7s} final error {v[-1] - target:+.2f} V")
        plt.plot(t * 1000, v, label=name)
    plt.axhline(target, color="k", ls="--", lw=1, label="Target")
    plt.title("Moving the panel from 24.0 V to 26.3 V")
    plt.xlabel("Time (ms)"); plt.ylabel("Panel voltage (V)"); plt.legend()
    plt.tight_layout()
    plt.savefig("2_pid_step.png", dpi=150)
    print("Saved 2_pid_step.png")
