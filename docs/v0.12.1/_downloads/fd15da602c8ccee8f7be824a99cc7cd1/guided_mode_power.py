"""
Measure the power carried by two guided modes
=============================================

A straight dielectric strip supports more than one transverse field profile.
Launch each mode separately with the same 2 W/m input and compare its signed
electric profile with the power that actually crosses two monitor lines.
"""

# sphinx_gallery_thumbnail_number = 2

import matplotlib.pyplot as plt
import numpy as np
from TypedUnit import ureg
from LightWave2D import Material
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid

# %%
# Use 40 solver samples per optical period so cycle averages need no
# interpolation. The launch is halfway along a long guide. The monitors are
# close to the launch and the run ends before a return from either end.
um = ureg.micrometer
grid = Grid(resolution=0.05 * um, size_x=24 * um, size_y=6 * um)
samples_per_period = 40
period = samples_per_period * grid.dt
wavelength = period * (299792458 * ureg.meter / ureg.second)
power = 2 * ureg.watt / ureg.meter
glass = Material(refractive_index=1.6)

# %%
figure, (profiles, powers) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")

for order in (0, 1):
    experiment = Experiment(grid=grid)
    experiment.add_waveguide(
        position_0=("left", "center"),
        position_1=("right", "center"),
        width=1 * um,
        material=glass,
    )
    source = experiment.add_guided_mode_source(
        position_0=("50%", "5%"),
        position_1=("50%", "95%"),
        wavelength=wavelength,
        direction=1,
        mode_index=order,
        power=power,
    )
    monitors = [
        experiment.add_flux_monitor(
            position_0=(x, "5%"), position_1=(x, "95%"), normal=1
        )
        for x in ("48%", "52%")
    ]
    result = experiment.run(
        duration=(10 * samples_per_period - 1) * grid.dt, store_fields=False
    )
    mode = result.guided_mode(source)
    transverse = (mode.coordinate - grid.y_stamp.mean()).to("µm").magnitude
    profiles.plot(transverse, mode.ez.to("kV/m").magnitude, label=f"Mode {order}")

    # Each record contains Ez and the signed tangential H at common spacetime
    # samples. Integrate their product across the aperture, then average each
    # complete period. Both normals point right, so left-going power is negative.
    for side, monitor, style in zip(("left", "right"), monitors, (":", "-")):
        record = result.flux_record(monitor)
        instantaneous = np.trapezoid(
            record.data[:, :, 0] * record.data[:, :, 1], dx=record.spacing, axis=1
        )
        cycle_power = instantaneous.reshape(-1, samples_per_period).mean(axis=1)
        cycle_time = (
            record.time_stamp.to("fs")
            .magnitude.reshape(-1, samples_per_period)
            .mean(axis=1)
        )
        powers.plot(
            cycle_time,
            cycle_power,
            style,
            color=f"C{order}",
            label=f"Mode {order}, {side}",
        )
        settled = cycle_power[5:].mean()
        print(f"Mode {order}, {side} of launch: {settled:.4f} W/m")
        if side == "right":
            assert abs(settled - 2) < 0.03

profiles.axvspan(-0.5, 0.5, color="0.85", zorder=-1, label="Core")
profiles.set(xlabel="Distance from guide center (µm)", ylabel="Incident Ez (kV/m)")
profiles.legend()
powers.axhline(2, linestyle="--", color="0.5", label="Requested")
powers.set(xlabel="Time (fs)", ylabel="Cycle-mean power (W/m)")
powers.legend(fontsize="small")
plt.show()

# %%
# The comparisons above share this physical layout.
experiment.plot()

# %%
# Over the last five periods, the right monitor reads 1.9990 W/m for mode
# zero and 2.0007 W/m for mode one. The fundamental keeps one sign across
# the core. The next mode changes sign at the center. Both carry the requested power downstream even though
# their peak fields differ. Compare the right and left traces after startup
# to check directionality. For a longer run, move the boundaries farther away
# or verify boundary absorption before interpreting late arrivals.
