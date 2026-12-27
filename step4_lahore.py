# STEP 4: What is this control worth over a real year in Lahore?

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from step1_panel import panel_curve

FILE = "lahore_weather_2025.csv"
URL = ("https://archive-api.open-meteo.com/v1/archive?latitude=31.55&longitude=74.34"
       "&start_date=2025-01-01&end_date=2025-12-31"
       "&hourly=shortwave_radiation,temperature_2m&timezone=Asia%2FKarachi&format=csv")
FIXED = {"Fixed at 26.3 V (datasheet value)": 26.3, "Fixed at 24.0 V": 24.0}
NOCT = 47        # panel temperature on a standard sunny day (C), a typical value


def load_weather():
    if not os.path.exists(FILE):
        print("Downloading Lahore weather...")
        data = pd.read_csv(URL, skiprows=3)          # the first 3 lines describe the place
        data.columns = ["time", "sun", "air_temp"]
        data.to_csv(FILE, index=False)
    data = pd.read_csv(FILE, parse_dates=["time"]).dropna()
    return data[data["sun"] > 10].copy()             # daylight hours only


def add_power(data):
    data["cell_temp"] = data["air_temp"] + data["sun"] * (NOCT - 20) / 800
    rows = []
    for sun, temp in zip(data["sun"], data["cell_temp"]):
        v, i = panel_curve(sun, temp)
        row = {"Best voltage every hour": (v * i).max()}
        for name, volts in FIXED.items():
            row[name] = volts * max(np.interp(volts, v, i, right=0), 0)
        rows.append(row)
    return data.join(pd.DataFrame(rows, index=data.index))


if __name__ == "__main__":
    data = add_power(load_weather())
    names = ["Best voltage every hour", *FIXED]
    year = data[names].sum() / 1000                  # watts for 1 hour each, so kWh
    for name in names:
        print(f"{name:35s} {year[name]:6.1f} kWh")
    for name in FIXED:
        gain = (year[names[0]] / year[name] - 1) * 100
        print(f"Gain over '{name}': {gain:.1f} %")

    monthly = data.groupby(data["time"].dt.month)[names].sum() / 1000
    lost = (1 - monthly[list(FIXED)].div(monthly[names[0]], axis=0)) * 100
    lost.plot.bar(figsize=(9, 4.5), rot=0)
    plt.title("Energy lost each month in Lahore by not adjusting the voltage (2025)")
    plt.xlabel("Month"); plt.ylabel("Energy lost (%)")
    plt.tight_layout()
    plt.savefig("4_lahore_year.png", dpi=150)
    print("Saved 4_lahore_year.png")
