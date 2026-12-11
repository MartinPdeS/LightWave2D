"""
Trace a guided mode along a dielectric strip
============================================

Launch the fundamental mode toward positive x and inspect the amplitude
across the core at two distances. Normalize each transverse cut separately
to compare shape even when the wave reaches one section later.
"""

import matplotlib.pyplot as plt
import numpy as np
from TypedUnit import ureg
from LightWave2D import Material
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid

um = ureg.micrometer
grid = Grid(resolution=0.05 * um, size_x=20 * um, size_y=8 * um)
experiment = Experiment(grid=grid)
experiment.add_waveguide(
    position_0=("left", "center"),
    position_1=("right", "center"),
    width=1 * um,
    material=Material(refractive_index=1.6),
)
experiment.add_cpml(thickness=16)
source = experiment.add_guided_mode_source(
    position_0=(3 * um, 1 * um),
    position_1=(3 * um, 7 * um),
    wavelength=1.55 * um,
    mode_index=0,
    direction=1,
)
monitor = experiment.add_field_monitor(
    position_0=(4 * um, 1 * um), position_1=(18 * um, 7 * um), wavelengths=1.55 * um
)
result = experiment.run(duration=135 * ureg.femtosecond, store_fields=False)
field = result.field_map(monitor)
print(f"Effective index {result.guided_mode(source).effective_index:.4f}")

# %%
# The field extends into the vacuum cladding. Look for one maximum near
# y = 4 µm and decaying tails on both sides of the shaded core.
figure, (image, cuts) = plt.subplots(1, 2, figsize=(9, 3.6), layout="constrained")
field.plot(wavelength=1.55 * um, ax=image)
cuts.axvspan(3.5, 4.5, color="0.9", label="Core")
for position, style in [(7, "-"), (14, "--")]:
    column = np.argmin(abs(field.x - position * um))
    profile = abs(field.ez[0, column])
    image.axvline(position, color="white", linestyle=style)
    cuts.plot(
        field.y.to("µm").magnitude,
        profile / profile.max(),
        style,
        label=f"x = {position} µm",
    )
cuts.set(xlabel="y (µm)", ylabel="Amplitude / local peak", title="Transverse profiles")
cuts.legend()
plt.show()

# %%
# Independent normalization removes information about propagation loss.
# For signed power in both directions, continue to :doc:`guided_mode_power`.
