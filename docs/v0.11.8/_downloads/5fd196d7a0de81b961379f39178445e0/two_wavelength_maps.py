"""
Separate two emitters by wavelength
===================================

Place two continuous point sources at different heights and drive each at its
own wavelength. A rectangular field monitor records both complex amplitudes
during a single run. Use a point detector inside the rectangle to check the
amplitude and phase independently.
"""

import matplotlib.pyplot as plt
import numpy as np
from TypedUnit import ureg
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid

um = ureg.micrometer
grid = Grid(resolution=0.075 * um, size_x=12 * um, size_y=9 * um)
experiment = Experiment(grid=grid)
wavelengths = np.array([1.31, 1.55]) * um
for height, wavelength in zip(("35%", "65%"), wavelengths):
    experiment.add_point_source(
        position=("35%", height), wavelength=wavelength, amplitude=1.0
    )
experiment.add_pml(width="12%", sigma_max=5000 * ureg.siemens / ureg.meter)

# %%
# Include the emitters and a downstream observation point. Field maps use
# every solver step even when storage of time-domain field frames is disabled.
monitor = experiment.add_field_monitor(
    wavelengths=wavelengths, position_0=("20%", "20%"), position_1=("80%", "80%")
)
probe = experiment.add_point_detector(position=("55%", "center"))

# %%
experiment.plot()

# %%
result = experiment.run(duration=150 * ureg.femtosecond, store_fields=False)
field = result.field_map(monitor)
assert result.Ez_t is None

# %%
# The amplitude is largest near the emitter at the selected wavelength.
# Wrapped phase shows the advancing wavefronts. Phase in weak-field regions
# is sensitive to small perturbations.
figure, axes = plt.subplots(2, 2, figsize=(9, 5.5), layout="constrained")
for row, wavelength in enumerate(wavelengths):
    field.plot(wavelength=wavelength, quantity="amplitude", ax=axes[row, 0])
    field.plot(wavelength=wavelength, quantity="phase", ax=axes[row, 1])
plt.show()

# %%
# At the probe cell, project the signed trace using the same finite observation
# window. Keeping the complex values checks the Fourier sign as well as the
# magnitude. The time vector is in seconds and the frequency is in Hz.
trace = result.trace(probe)
frequency = 299792458 / wavelengths.to("meter").magnitude
phase = -2j * np.pi * frequency[:, None] * trace.time.to("second").magnitude
projection = 2 * np.mean(trace.ez * np.exp(phase), axis=1)
ix = np.argmin(abs(field.x - grid.x_stamp[probe.p0.x_index]))
iy = np.argmin(abs(field.y - grid.y_stamp[probe.p0.y_index]))
np.testing.assert_allclose(field.ez[:, ix, iy], projection, atol=1e-10)
print(f"Map shape (wavelength, x, y): {field.ez.shape}")
print(f"Complex map storage: {field.ez.nbytes / 1024:.0f} KiB")
