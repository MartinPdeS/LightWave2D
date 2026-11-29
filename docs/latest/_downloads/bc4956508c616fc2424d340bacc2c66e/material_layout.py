"""
Check the refractive index of a patterned dielectric
====================================================

A device has a square pad and a circular inclusion made of the same glass.
An air hole cuts through the pad. Before adding a source, inspect the index
map and verify what a field sample sees in each region.
"""

import matplotlib.pyplot as plt
import numpy as np
from TypedUnit import ureg
from LightWave2D import Material
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid

# %%
# Share the material between two components. The background is vacuum. Add
# the hole last so its mask replaces the glass at the overlapping samples.
um = ureg.micrometer
grid = Grid(resolution=0.1 * um, size_x=12 * um, size_y=6 * um, strict_positions=True)
experiment = Experiment(grid=grid)
glass = Material(refractive_index=1.5)
air = Material(refractive_index=1.0)
experiment.add_square(position=(4 * um, 3 * um), side_length=4 * um, material=glass)
experiment.add_circle(position=(9 * um, 3 * um), radius=1.4 * um, material=glass)
experiment.add_circle(position=(4 * um, 3 * um), radius=0.8 * um, material=air)

# %%
# The mesh stores absolute permittivity. The corner is in vacuum, so dividing
# by its permittivity yields relative permittivity. For these lossless,
# nonmagnetic materials its square root gives the refractive index.
epsilon = experiment.get_epsilon()
index = np.sqrt((epsilon / epsilon[0, 0]).to("").magnitude)
samples = [(4, 3), (4, 4.5), (9, 3), (11, 5)]
measured = []
for x, y in samples:
    cell = grid.get_coordinate(x=x * um, y=y * um)
    measured.append(index[cell.x_index, cell.y_index])
np.testing.assert_allclose(measured, [1.0, 1.5, 1.5, 1.0])

figure, axes = plt.subplots(figsize=(7, 3.6), layout="constrained")
image = axes.pcolormesh(
    grid.x_stamp.to("µm").magnitude,
    grid.y_stamp.to("µm").magnitude,
    index.T,
    cmap="cividis",
    shading="auto",
)
for (x, y), value in zip(samples, measured):
    axes.plot(x, y, "o", markersize=5, markerfacecolor="white", markeredgecolor="black")
    axes.annotate(
        f"{value:.1f}",
        (x, y),
        xytext=(6, 3),
        textcoords="offset points",
        bbox=dict(facecolor="white", edgecolor="none", pad=1),
    )
axes.set(xlabel="x (µm)", ylabel="y (µm)", aspect="equal")
figure.colorbar(image, ax=axes, label="Refractive index", ticks=[1.0, 1.5])
plt.show()

# %%
# Reversing the pad and hole calls fills the hole back in. This particular
# check catches mistakes that a geometry outline alone would hide.
