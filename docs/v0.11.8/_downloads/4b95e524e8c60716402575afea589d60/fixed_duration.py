"""
Compare pulse arrival at a fixed physical duration
==================================================

Halving the cell spacing also halves the Courant time step. To see whether a
pulse arrives at the same time on three grids, keep the source, probe and
observation window fixed in physical units. Compare the signed traces on
their own time axes.
"""

# sphinx_gallery_thumbnail_number = 2

import matplotlib.pyplot as plt
import numpy as np
from TypedUnit import ureg
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid

# %%
# Launch a vertical line pulse at x = 4 µm and sample it at x = 7 µm. A direct
# wave in vacuum needs about 10 fs to cross that gap. The source peaks at 4 fs,
# so look for the first positive peak near 14 fs. The plotted window ends before
# a reflection from the x boundaries can return to the probe.
um = ureg.micrometer
fs = ureg.femtosecond
duration = 19 * fs

# %%
figure, axes = plt.subplots(figsize=(6.6, 3.4), layout="constrained")

for spacing in (0.2, 0.1, 0.05):
    grid = Grid(resolution=spacing * um, size_x=16 * um, size_y=12 * um)
    experiment = Experiment(grid=grid)
    experiment.add_line_pulse(
        position_0=(4 * um, 2 * um),
        position_1=(4 * um, 10 * um),
        duration=1.5 * fs,
        delay=4 * fs,
        amplitude=1.0,
    )
    probe = experiment.add_point_detector(position=(7 * um, 6 * um))
    result = experiment.run(duration=duration, store_fields=False)
    trace = result.trace(probe)
    peak = np.argmax(trace.ez)
    print(
        f"{spacing:.2f} µm cells: {len(trace.time)} samples, peak at {trace.time[peak].to('fs'):.2f~P}"
    )
    assert duration <= trace.time[-1] < duration + grid.dt

    # Normalize each trace to its own positive peak to compare timing and shape.
    axes.plot(
        trace.time.to("fs").magnitude,
        trace.ez / trace.ez[peak],
        label=f"{spacing:g} µm",
    )

axes.axvline(14, color="0.4", linestyle=":", label="Direct arrival estimate")
axes.set(xlabel="Time (fs)", ylabel="Field / peak field", xlim=(6, 19))
axes.legend()
plt.show()

# %%
# The comparisons above share this physical layout.
experiment.plot()

# %%
# The three traces have 42, 82 and 163 samples. Their first peaks arrive at
# 14.15, 13.92 and 13.92 fs, respectively. The final timestamps can differ by
# a fraction of a step because each run includes
# the first solver time that reaches the requested duration. Use a common time
# coordinate for interpolation if you need a pointwise difference.
