"""
Find a detector sample in a field snapshot
==========================================

Can a point trace reproduce the value in a saved frame? Record a short
pulse at every step and save the full field every eighth step. Compare the
probe with the corresponding pixel at every shared timestamp.
"""

import matplotlib.pyplot as plt
import numpy as np
from TypedUnit import ureg
from LightWave2D.grid import Grid
from LightWave2D.experiment import Experiment

um = ureg.micrometer
grid = Grid(resolution=0.075 * um, size_x=15 * um, size_y=9 * um)
experiment = Experiment(grid=grid)
experiment.add_cpml(thickness=15)
experiment.add_point_pulse(
    position=(3 * um, 4.5 * um),
    amplitude=1,
    duration=1.5 * ureg.femtosecond,
    delay=6 * ureg.femtosecond,
)
probe = experiment.add_point_detector(position=(9 * um, 5.25 * um))
result = experiment.run(duration=34 * ureg.femtosecond, field_every=8)
trace = result.trace(probe)

# %%
# Field history has axes (time, x, y). The unequal probe coordinates make
# an axis swap visible. Transpose only when plotting against x and y.
pixels = result.Ez_t[:, probe.p0.x_index, probe.p0.y_index]
np.testing.assert_array_equal(pixels, trace.ez[::8])
frames = result.recorded_time_stamp.to("fs").magnitude
figure, (snapshot, signal) = plt.subplots(1, 2, figsize=(9, 3.3), layout="constrained")
limit = abs(result.Ez_t[-1]).max()
image = snapshot.pcolormesh(
    grid.x_stamp.to("µm").magnitude,
    grid.y_stamp.to("µm").magnitude,
    result.Ez_t[-1].T,
    cmap="RdBu_r",
    shading="auto",
    vmin=-limit,
    vmax=limit,
)
snapshot.plot(
    grid.x_stamp[probe.p0.x_index].to("µm").magnitude,
    grid.y_stamp[probe.p0.y_index].to("µm").magnitude,
    "ko",
    markerfacecolor="white",
    label="Probe",
)
snapshot.set(
    aspect="equal",
    xlabel="x (µm)",
    ylabel="y (µm)",
    title=f"Signed field at {frames[-1]:.1f} fs",
)
snapshot.legend(loc="lower right")
signal.plot(trace.time.to("fs").magnitude, trace.ez, color="#006b83", label="Detector")
signal.plot(
    frames, pixels, "o", ms=4, color="#bb4d17", fillstyle="none", label="Stored pixel"
)
signal.set(
    xlabel="Time (fs)",
    ylabel="Electric field (solver units)",
    title="Same cell, two sampling rates",
)
signal.legend()
plt.show()

# %%
# Every circle lies on the continuous trace. The detector resolves the peak
# between frames without requiring eight times as much field storage.
