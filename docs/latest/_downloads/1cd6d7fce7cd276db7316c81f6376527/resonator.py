"""
Couple a bus waveguide to a dielectric ring
===========================================

Launch the fundamental mode into a straight bus and watch field enter a
nearby ring. The coupling gap is measured between the material edges. A
single illumination wavelength reveals whether the ring is excited; locating
a resonance requires measuring its response across wavelength.
"""

# sphinx_gallery_thumbnail_number = 2

import matplotlib.pyplot as plt
from TypedUnit import ureg
from LightWave2D import Material
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid

um = ureg.micrometer
grid = Grid(resolution=0.08 * um, size_x=24 * um, size_y=14 * um)
experiment = Experiment(grid=grid)
glass = Material(refractive_index=1.65)
bus_center = 3 * um
bus_width = 1 * um
gap = 0.24 * um
inner_radius = 2.7 * um
ring_width = 0.8 * um
ring_y = bus_center + bus_width / 2 + gap + inner_radius + ring_width

experiment.add_waveguide(
    position_0=("left", bus_center),
    position_1=("right", bus_center),
    width=bus_width,
    material=glass,
)
experiment.add_ring_resonator(
    position=(12 * um, ring_y),
    inner_radius=inner_radius,
    width=ring_width,
    material=glass,
)
experiment.add_cpml(thickness=12)
experiment.add_guided_mode_source(
    position_0=(4 * um, 1.5 * um),
    position_1=(4 * um, 4.5 * um),
    wavelength=1.55 * um,
    power=1 * ureg.watt / ureg.meter,
)
# %%
experiment.plot()

# %%
# The packet must reach the coupler and propagate around a circumference
# of about 20 µm. Keep sparse frames over 190 fs to capture both
# the early bus field and later circulation.
result = experiment.run(duration=190 * ureg.femtosecond, field_every=20)

# %%
result.plot_frame(
    time=165 * ureg.femtosecond, quantity="abs_ez", colormap="magma", enhance_contrast=2
)
plt.show()

# %%
# The display clips magnitudes above half the peak to reveal the weaker
# field in the ring. The saved field values retain their original scale.
# To animate the stored frames locally, run the following line. Set
# ``save_as`` to a new GIF path to export a copy.
#
# .. code-block:: python
#
#    animation = result.render_propagation(skip_frame=1, enhance_contrast=2, fps=20)
