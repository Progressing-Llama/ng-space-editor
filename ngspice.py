import subprocess

# Run ngspice_con on your circuit file
subprocess.run(["ngspice_con", "-b", "-o", "sim.log", "prac_2.cir"])

import pandas as pd

# ngspice wrdata outputs two columns: frequency, value
df = pd.read_csv("rc_out.csv", delim_whitespace=True, comment="*", header=None)
print(df)
freq = df[0].values
vout = df[1].values

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import ScalarFormatter

# load data
df = pd.read_csv("rc_out.csv", delim_whitespace=True, header=None)
time = df[0].values
vout = df[1].values

fig, ax = plt.subplots(figsize=(6,4))
ax.plot(time, vout, label="V(out)", color="yellow")

# Set 5% margin to avoid edge labels
ax.margins(x=0.05, y=0.05)

ax.set_xlabel("Time", color="white")
ax.set_ylabel("Voltage (V)", color="white")
ax.set_title("Transient Response", color="white")

# ✅ ngspice-like auto scaling for axis units
formatter_x = ScalarFormatter(useMathText=True)
formatter_x.set_powerlimits((-3, 3))  # auto switch between e.g. s, ms, µs
ax.xaxis.set_major_formatter(formatter_x)

formatter_y = ScalarFormatter(useMathText=True)
formatter_y.set_powerlimits((-3, 3))
ax.yaxis.set_major_formatter(formatter_y)

# ngspice dark theme
ax.set_facecolor("black")
fig.patch.set_facecolor("black")
ax.tick_params(colors="white")

for spine in ax.spines.values():
    spine.set_visible(True)
    spine.set_color("white")
    spine.set_linewidth(1.2)

ax.grid(True, which="both", linestyle="-", color="gray", linewidth=0.6)
ax.legend(facecolor="black", edgecolor="white", labelcolor="white")

plt.tight_layout()
plt.show()



