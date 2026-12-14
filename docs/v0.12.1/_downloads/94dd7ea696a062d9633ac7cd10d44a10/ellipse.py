"""
Rotate an ellipse and compare its transmitted field
===================================================

Turn a dielectric ellipse through 90 degrees while keeping its center,
area and illumination fixed. Compare the spatial distribution of the
electric-field amplitude at the driving wavelength.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse
from TypedUnit import ureg
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid

um = ureg.micrometer
grid = Grid(resolution=0.1 * um, size_x=18 * um, size_y=12 * um)
maps = []
for angle in (0, 90):
    experiment = Experiment(grid=grid)
    experiment.add_cpml(thickness=12)
    experiment.add_ellipse(
        position=(8 * um, 6 * um),
        width=3 * um,
        height=6 * um,
        epsilon_r=2,
        rotation=angle,
    )
    experiment.add_line_source(
        wavelength=1.55 * um,
        position_0=(3 * um, 2 * um),
        position_1=(3 * um, 10 * um),
        amplitude=1,
    )
    monitor = experiment.add_field_monitor(
        position_0=(4 * um, 2 * um),
        position_1=(16 * um, 10 * um),
        wavelengths=1.55 * um,
    )
    result = experiment.run(duration=120 * ureg.femtosecond, store_fields=False)
    maps.append(result.field_map(monitor))

# %%
# Use one color limit for both orientations. The projection includes the
# initial transient, so both simulations must cover the same duration.
limit = max(np.abs(field.ez).max() for field in maps)
figure, panels = plt.subplots(1, 2, figsize=(9, 3.8), sharey=True, layout="constrained")
for panel, field, angle in zip(panels, maps, (0, 90)):
    image = panel.pcolormesh(
        field.x.to("µm").magnitude,
        field.y.to("µm").magnitude,
        abs(field.ez[0]).T,
        vmin=0,
        vmax=limit,
        shading="auto",
        cmap="inferno",
    )
    panel.add_patch(
        Ellipse((8, 6), 3, 6, angle=angle, fill=False, color="white", linestyle="--")
    )
    panel.set(title=f"Rotation {angle}°", xlabel="x (µm)", aspect="equal")
panels[0].set_ylabel("y (µm)")
figure.colorbar(image, ax=panels, label="Field amplitude (solver units)", shrink=0.8)
plt.show()

# %%
# Compare the bright regions to the right of each dashed outline. Rotation
# changes both the path length through glass and the curvature of the exit
# face. A bright local maximum alone does not measure total transmission.
