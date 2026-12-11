"""
Measure a scatterer against an empty-domain reference
======================================================

How much of an incident pulse returns through an upstream aperture? Run the
same source twice and add a dielectric circle on the second pass. Subtract
the incident electric and magnetic fields before forming the reflected power.
"""

# %%
# Build the reference
import matplotlib.pyplot as plt
import numpy as np
from TypedUnit import ureg
from LightWave2D import Material
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid

um = ureg.micrometer
grid = Grid(
    resolution=0.125 * um, size_x=20 * um, size_y=12 * um, strict_positions=True
)
experiment = Experiment(grid=grid)
experiment.add_line_pulse(
    position_0=("20%", "25%"),
    position_1=("20%", "75%"),
    amplitude=1.0,
    duration=2 * ureg.femtosecond,
    delay=6 * ureg.femtosecond,
)
experiment.add_pml(width="10%", sigma_max=5000 * ureg.siemens / ureg.meter)
upstream = experiment.add_flux_monitor(
    position_0=("30%", "20%"), position_1=("30%", "80%"), normal=1
)
downstream = experiment.add_flux_monitor(
    position_0=("80%", "20%"), position_1=("80%", "80%"), normal=1
)
duration = 120 * ureg.femtosecond
reference = experiment.run(duration=duration, store_fields=False)

# %%
# Measure the circle
experiment.add_circle(
    position=("55%", "center"), radius=1 * um, material=Material(refractive_index=2)
)

# %%
experiment.plot()

# %%
sample = experiment.run(duration=duration, store_fields=False)
incident = reference.flux_record(upstream).spectrum(window="boxcar")
reflected = sample.flux_record(upstream).spectrum(
    window="boxcar", subtract=reference.flux_record(upstream)
)
outgoing = sample.flux_record(downstream).spectrum(window="boxcar")
baseline = reference.flux_record(downstream).spectrum(window="boxcar")
reflection = -reflected.normalized(incident, cutoff=0.01)
transmission = outgoing.normalized(baseline, cutoff=0.01)

# %%
# Keep positive-frequency bins where both reference powers exceed 1% of their
# respective peak magnitudes. Show the reference spectra alongside the ratios
# so the reader can see which part of the incident band supports the comparison.
frequency = incident.frequency / 1e12
band = (frequency > 0) & np.isfinite(reflection) & np.isfinite(transmission)
assert np.count_nonzero(band) >= 3

# %%
figure, (illumination, ratios) = plt.subplots(
    2, 1, sharex=True, figsize=(7, 5), layout="constrained"
)
for spectrum, label in ((incident, "Upstream"), (baseline, "Downstream")):
    illumination.plot(
        frequency, abs(spectrum.power) / np.max(abs(spectrum.power)), label=label
    )
illumination.axhline(0.01, color="0.5", linestyle=":", label="Cutoff")
illumination.set(ylabel="Relative reference power", yscale="log", ylim=(0.003, 2))
illumination.legend()
for values, label in ((reflection, "Reflected"), (transmission, "Transmitted")):
    ratios.plot(frequency, np.where(band, values, np.nan), ".-", label=label)
ratios.set(
    xlabel="Frequency (THz)",
    ylabel="Power ratio",
    xlim=(0, frequency[band].max() * 1.04),
)
ratios.legend()
plt.show()

# %%
# The minus sign gives positive reflectance for a wave traveling toward
# negative x. The two finite lines collect only part of the scattered field,
# and each ratio uses its own reference aperture. Their sum need not be one.
