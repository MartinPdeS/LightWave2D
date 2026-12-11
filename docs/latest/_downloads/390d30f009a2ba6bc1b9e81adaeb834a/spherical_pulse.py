"""
Separate an incident pulse from the scattered field
===================================================

What part of a field map comes from the circle? Run the experiment once
in vacuum and once with glass. Subtract the signed fields at the same time
to reveal the wave traveling back toward the source.
"""

import matplotlib.pyplot as plt
import numpy as np
from TypedUnit import ureg
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid

um = ureg.micrometer
grid = Grid(resolution=0.1 * um, size_x=18 * um, size_y=12 * um)
experiment = Experiment(grid=grid)
experiment.add_cpml(thickness=12)
experiment.add_line_pulse(
    position_0=(3 * um, 2 * um),
    position_1=(3 * um, 10 * um),
    duration=2 * ureg.femtosecond,
    delay=8 * ureg.femtosecond,
    amplitude=1,
)
settings = dict(duration=38 * ureg.femtosecond, field_every=10)
reference = experiment.run(**settings)
experiment.add_circle(position=(9 * um, 6 * um), radius=2 * um, epsilon_r=2.25)
sample = experiment.run(**settings)

# %%
# Compare the last common frame on one symmetric color scale. The dashed
# outline locates the circle, including its intended position in the control.
np.testing.assert_array_equal(
    reference.recorded_time_stamp.magnitude, sample.recorded_time_stamp.magnitude
)
incident = reference.Ez_t[-1]
total = sample.Ez_t[-1]
fields = [incident, total, total - incident]
limit = np.max(np.abs(fields))
figure, panels = plt.subplots(
    1, 3, figsize=(10, 3.2), sharey=True, layout="constrained"
)
for panel, values, title in zip(panels, fields, ["Vacuum", "With glass", "Difference"]):
    image = panel.pcolormesh(
        grid.x_stamp.to("µm").magnitude,
        grid.y_stamp.to("µm").magnitude,
        values.T,
        cmap="RdBu_r",
        vmin=-limit,
        vmax=limit,
        shading="auto",
    )
    panel.add_patch(plt.Circle((9, 6), 2, fill=False, linestyle="--", color="0.3"))
    panel.set(title=title, xlabel="x (µm)", aspect="equal")
panels[0].set_ylabel("y (µm)")
figure.colorbar(image, ax=panels, label="Signed field (solver units)", shrink=0.8)
figure.suptitle(f"Pulse at {sample.recorded_time_stamp[-1].to('fs').magnitude:.1f} fs")
plt.show()

# %%
# In the difference map the missing incident pulse also leaves a feature
# downstream. To measure outward scattered power, subtract both electric
# and magnetic fields on a closed contour as in :doc:`reference_flux`.
