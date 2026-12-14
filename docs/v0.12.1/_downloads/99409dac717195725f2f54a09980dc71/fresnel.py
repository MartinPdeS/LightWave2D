"""
Does a dielectric interface reflect the predicted field?
========================================================

A pulse traveling from vacuum into glass returns with the opposite sign.
Measure that sign and amplitude for five refractive indices, then repeat
with half the cell spacing. This benchmark uses only the public Python API.
"""

import matplotlib.pyplot as plt
import numpy as np
from TypedUnit import ureg
from LightWave2D import Material
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid

# %%
# Isolate one interface
# ---------------------
#
# A vertical strip spanning x = 14 to 34 µm gives a flat entrance face. The source
# peaks at 8 fs. The path from source to interface and back to the probe is
# 9 µm, so the echo should peak near 38 fs. Stop at 48 fs, before signals
# from the ends of the source, the box walls or the back face can return.
um = ureg.micrometer
fs = ureg.femtosecond


def measure(*, spacing, index):
    """Record the signed field in front of a planar interface.

    Parameters
    ----------
    spacing : float
        Cell spacing in micrometers.
    index : float
        Refractive index of the lossless strip. One gives the vacuum control.

    Returns
    -------
    DetectorTrace
        Signed electric field in solver units and its physical timestamps.
    """
    grid = Grid(resolution=spacing * um, size_x=36 * um, size_y=40 * um)
    experiment = Experiment(grid=grid)
    experiment.add_line_pulse(
        position_0=(8 * um, 2 * um),
        position_1=(8 * um, 38 * um),
        duration=2 * fs,
        delay=8 * fs,
        amplitude=1,
    )
    experiment.add_waveguide(
        position_0=(24 * um, "bottom"),
        position_1=(24 * um, "top"),
        width=20 * um,
        material=Material(refractive_index=index),
    )
    probe = experiment.add_point_detector(position=(11 * um, 20 * um))
    return experiment.run(duration=48 * fs, store_fields=False).trace(probe)


# %%
# Compare with the Fresnel coefficient
# -------------------------------------
#
# At normal incidence the signed electric-field ratio is
# :math:`r=(1-n)/(1+n)`. The power reflectance is :math:`|r|^2`.
# Subtract the vacuum trace before finding the negative peak. A power-only
# comparison would miss a sign reversal.
indices = np.linspace(1, 2, 5)
expected = (1 - indices) / (1 + indices)
figure, (amplitudes, errors) = plt.subplots(
    2,
    1,
    figsize=(7, 5.4),
    sharex=True,
    layout="constrained",
    gridspec_kw={"height_ratios": [2, 1]},
)
dense = np.linspace(1, 2, 201)
amplitudes.plot(dense, (1 - dense) / (1 + dense), color="0.2", label="Fresnel")
errors.axhline(0, color="0.5", linestyle=":")
maximum_errors = []
for spacing, marker, color in [(0.125, "o", "#c55222"), (0.0625, "x", "#006b83")]:
    reference = measure(spacing=spacing, index=1)
    times = reference.time.to("fs").magnitude
    incident = reference.ez[times < 26].max()
    echo = (times > 30) & (times < 46)
    ratios = []
    for index in indices:
        sample = measure(spacing=spacing, index=index)
        ratios.append((sample.ez - reference.ez)[echo].min() / incident)
    residual = np.asarray(ratios) - expected
    amplitudes.plot(
        indices,
        ratios,
        marker,
        ms=8,
        fillstyle="none",
        color=color,
        label=f"{spacing * 1000:g} nm cells",
    )
    errors.plot(indices, residual, marker=marker, fillstyle="none", color=color)
    print(
        f"{spacing * 1000:g} nm cells, maximum absolute error {max(abs(residual)):.5f}"
    )
    maximum_errors.append(max(abs(residual)))
    assert ratios[0] == 0 and ratios[-1] < 0
    assert max(abs(residual)) < 0.03

assert maximum_errors[1] < maximum_errors[0] / 2
amplitudes.set_ylabel("Reflected / incident field")
amplitudes.legend()
errors.set(xlabel="Refractive index", ylabel="FDTD − Fresnel", xticks=indices)
plt.show()

# %%
# At index two, look for a field ratio near −1/3 and a power fraction
# near 1/9. The lower panel resolves the error in the field ratio.
# The tolerance of 0.03 applies to this pulse and grid pair. Change the
# pulse width and repeat the refinement before extending it to a new band.
