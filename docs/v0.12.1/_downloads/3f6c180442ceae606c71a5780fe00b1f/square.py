"""
Scan the field behind a square inclusion
========================================

Measure a transverse line of the field 2 µm beyond a square. Compare
the line with a vacuum reference to distinguish the effect of the square
from the finite width of the illuminating source.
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
experiment.add_line_source(
    position_0=(3 * um, 2 * um),
    position_1=(3 * um, 10 * um),
    amplitude=1,
    wavelength=1.55 * um,
)
monitor = experiment.add_field_monitor(
    position_0=(4 * um, 2 * um), position_1=(16 * um, 10 * um), wavelengths=1.55 * um
)
settings = dict(duration=120 * ureg.femtosecond, store_fields=False)
vacuum = experiment.run(**settings).field_map(monitor)
experiment.add_square(position=(8 * um, 6 * um), side_length=4 * um, epsilon_r=2)
glass = experiment.run(**settings).field_map(monitor)

# %%
# Find the nearest recorded column using physical coordinates. Both line
# profiles use the same Fourier projection and amplitude scale.
column = np.argmin(abs(glass.x - 12 * um))
figure, (image, profile) = plt.subplots(1, 2, figsize=(9, 3.6), layout="constrained")
glass.plot(wavelength=1.55 * um, ax=image)
image.axvline(glass.x[column].to("µm").magnitude, color="white", linestyle="--")
for field, label, style in [(vacuum, "Vacuum", "--"), (glass, "Square", "-")]:
    profile.plot(
        field.y.to("µm").magnitude, abs(field.ez[0, column]), style, label=label
    )
profile.axvspan(4, 8, alpha=0.1, color="0.3", label="Projected width")
profile.set(
    xlabel="y (µm)",
    ylabel="Field amplitude (solver units)",
    title="Profile at x = 12 µm",
)
profile.legend()
plt.show()

# %%
# The shaded interval projects the square onto the scan. Peaks outside
# that interval show why a single on-axis detector cannot capture the
# entire diffraction pattern.
