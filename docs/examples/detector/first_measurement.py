"""
Measure a pulse beyond a dielectric circle
==========================================

Place a detector downstream of a circle and record the signed electric field
as a pulse crosses the domain. Keep a sparse field history so that a detector
measurement can also be located in the field map.
"""

# sphinx_gallery_thumbnail_number = 2

# %%
# Define the domain
from TypedUnit import ureg
import matplotlib.pyplot as plt
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid

grid = Grid(
    resolution=0.125 * ureg.micrometer,
    size_x=16 * ureg.micrometer,
    size_y=8 * ureg.micrometer,
    n_steps=240,
    strict_positions=True,
)
experiment = Experiment(grid=grid)

# %%
# Place the source, circle and probe
experiment.add_line_pulse(
    position_0=("20%", "30%"),
    position_1=("20%", "70%"),
    duration=2 * ureg.femtosecond,
    delay=6 * ureg.femtosecond,
    amplitude=1.0,
)
experiment.add_circle(
    position=("50%", "center"), radius=1 * ureg.micrometer, epsilon_r=2.25
)
probe = experiment.add_point_detector(position=("75%", "center"))
experiment.add_cpml(thickness=12)

# %%
experiment.plot()

# %%
# Record the run
result = experiment.run(field_every=8, detector_every=1)
trace = result.trace(probe)
assert result.Ez_t.shape == (30, 128, 64)
assert trace.time.shape == trace.ez.shape == (240,)

# %%
# Locate the pulse as it passes the probe. The requested time is rounded
# to the nearest stored frame.

# %%
result.plot_frame(colormap="RdBu_r", time=36 * ureg.femtosecond)
plt.show()

# %%
# Inspect the signed electric field
figure, axes = plt.subplots()
axes.plot(trace.time.to("femtosecond").magnitude, trace.ez)
axes.axvline(36, color="0.35", linestyle=":", label="Snapshot request")
axes.legend()
axes.set(xlabel="Time (fs)", ylabel="Electric field (solver units)")
plt.show()
