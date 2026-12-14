"""
How much of a pulse returns from the boundary?
==============================================

An echo can look like a second scatterer. Leave the domain empty and send a
pulse toward the left wall. Compare the bare wall with a 20-cell convolutional
perfectly matched layer (CPML) using the same source, probe and time step.
"""

import matplotlib.pyplot as plt
import numpy as np
from TypedUnit import ureg
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid

# %%
# Predict the arrival times
# -------------------------
#
# The pulse peaks at 8 fs. It travels 2 µm to the probe, 10 µm via the
# entrance to the absorbing layer and 14 µm via the wall. At approximately
# 0.30 µm/fs the corresponding peaks arrive near 15, 41 and 55 fs.
um = ureg.micrometer
fs = ureg.femtosecond
grid = Grid(resolution=0.1 * um, size_x=26 * um, size_y=48 * um, n_steps=250)
experiment = Experiment(grid=grid)
experiment.add_line_pulse(
    position_0=(8 * um, "10%"),
    position_1=(8 * um, "90%"),
    duration=2 * fs,
    delay=8 * fs,
    amplitude=1,
)
probe = experiment.add_point_detector(position=(6 * um, "center"))
bare = experiment.run(store_fields=False).trace(probe)
experiment.add_cpml(thickness=20)
absorbed = experiment.run(store_fields=False).trace(probe)

# %%
# Measure the returning field
# ----------------------------
#
# Start the gate after the direct pulse has passed and before the earliest
# expected echo. Use 20 times the logarithm for a field amplitude ratio.
# Check the bare wall too, so a silent source cannot pass the test.
time = bare.time.to("fs").magnitude
late = time > 32
wall = np.max(np.abs(bare.ez[late]))
ratio = np.max(np.abs(absorbed.ez[late])) / wall
assert wall > 0.5
np.testing.assert_allclose(absorbed.ez[~late], bare.ez[~late], atol=1e-7)
assert 0 < ratio < 1e-3
print(f"Peak echo relative to the bare wall: {20 * np.log10(ratio):.1f} dB")

figure, (pulse, echo) = plt.subplots(2, 1, figsize=(7, 5), layout="constrained")
pulse.axvspan(32, time[-1], color="#eaeef4", label="Echo gate")
for record, label, style, color in (
    (bare, "Bare wall", "-", "#ac4522"),
    (absorbed, "20-cell CPML", "--", "#006b83"),
):
    pulse.plot(time, record.ez / wall, style, color=color, label=label)
    echo.semilogy(time[late], abs(record.ez[late]) / wall, style, color=color)
pulse.set(xlim=(0, time[-1]), ylabel="Signed field / wall peak", xlabel="Time (fs)")
pulse.legend(ncol=3, fontsize=9, loc="lower left")
echo.axhline(1e-3, color="0.3", linestyle=":", label="−60 dB threshold")
echo.set(
    xlim=(32, time[-1]),
    ylim=(1e-10, 3),
    ylabel="Absolute field / wall peak",
    xlabel="Time (fs)",
)
echo.legend(loc="upper left")
plt.show()

# %%
# The early traces overlap. On the lower logarithmic axis the residual
# remains below the threshold even near the wall return. This check covers
# normal incidence in vacuum over this time gate. Moving the source or
# changing the pulse width requires a new gate.
