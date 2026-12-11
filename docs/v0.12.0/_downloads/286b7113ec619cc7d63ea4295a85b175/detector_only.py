"""
How often should a probe record a wave?
=======================================

Compare three detector sampling intervals for a 1.55 µm source. All runs
advance the same electromagnetic field. Only the number of saved samples
changes. A coarse recording can make the wave appear to oscillate too slowly.
"""

import matplotlib.pyplot as plt
import numpy as np
from TypedUnit import ureg
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid

um = ureg.micrometer
grid = Grid(resolution=0.1 * um, size_x=16 * um, size_y=10 * um)
experiment = Experiment(grid=grid)
experiment.add_line_source(
    position_0=(3 * um, 2 * um),
    position_1=(3 * um, 8 * um),
    wavelength=1.55 * um,
    amplitude=1,
)
detector = experiment.add_point_detector(position=(9 * um, 5 * um))
experiment.add_cpml(thickness=15)

# %%
# The optical period is about 5.17 fs. Sampling every fifth step gives
# about four samples per period. Every fifteenth step exceeds half a period
# and violates the Nyquist sampling condition.
figure, axes = plt.subplots(figsize=(7, 3.5), layout="constrained")
for interval, style in [(1, "-"), (5, "o"), (15, "s--")]:
    result = experiment.run(
        duration=65 * ureg.femtosecond, store_fields=False, detector_every=interval
    )
    assert result.Ez_t is None
    trace = result.trace(detector)
    if interval == 1:
        full = trace.ez
    np.testing.assert_array_equal(trace.ez, full[::interval])
    spacing = (grid.dt * interval).to("fs").magnitude
    axes.plot(
        trace.time.to("fs").magnitude,
        trace.ez,
        style,
        ms=4,
        label=f"Δt = {spacing:.2f} fs",
    )
    print(f"Every {interval} step(s) stores {len(trace.ez)} samples")

axes.set(xlim=(32, 63), xlabel="Time (fs)", ylabel="Electric field (solver units)")
axes.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.17))
plt.show()

# %%
# The squares are correct individual measurements. Connecting them creates
# a false low frequency. Choose the recording interval from the highest
# frequency needed in the analysis, including any broadband transients.
