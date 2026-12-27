# STEP 5: My tuning test. What happens when I change the I part of the PID?

import numpy as np
import matplotlib.pyplot as plt
from step2_pid import step_test

P, D = 0.02, 4e-5
I_VALUES = [3, 6, 9, 12, 15, 20, 21, 28]        # <-- choose your own values here

START, TARGET = 24.0, 26.3

if __name__ == "__main__":
    plt.figure(figsize=(9, 5))
    for i_gain in I_VALUES:
        t, v = step_test((P, i_gain, D), START, TARGET)
        overshoot = max(0, (v.max() - TARGET) / (TARGET - START) * 100)
        outside = np.where(abs(v - TARGET) > 0.02 * (TARGET - START))[0]
        settled = outside[-1] < len(v) - 2
        time = f"{(t[outside[-1]] - 0.01) * 1000:.1f} ms" if settled else "never"
        print(f"I = {i_gain:<5} overshoot {overshoot:5.1f} %   settles: {time}")
        plt.plot(t * 1000, v, label=f"I = {i_gain}")
    plt.axhline(TARGET, color="k", ls="--", lw=1, label="Target")
    plt.xlim(5, 60)
    plt.title("Changing only the I part of the PID controller")
    plt.xlabel("Time (ms)"); plt.ylabel("Panel voltage (V)"); plt.legend()
    plt.tight_layout()
    plt.savefig("5_tuning.png", dpi=150)
    print("Saved 5_tuning.png")
