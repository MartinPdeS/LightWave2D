"""
Follow a wave through a dielectric circle
=========================================

A 1.55 µm wave enters a circle with refractive index 1.5. Look for closer
wavefronts inside the glass and a curved wavefront beyond the exit surface.
"""

import matplotlib.pyplot as plt
from TypedUnit import ureg
from LightWave2D import Material
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid

# %%
# The wavelength in glass is about 1.03 µm. A 0.1 µm cell gives roughly
# ten samples per wavelength there, enough for a first qualitative view.
um = ureg.micrometer
grid = Grid(resolution=0.1 * um, size_x=18 * um, size_y=12 * um)
experiment = Experiment(grid=grid)
experiment.add_cpml(thickness=12)
experiment.add_circle(
    position=(9 * um, 6 * um), radius=2 * um, material=Material(refractive_index=1.5)
)
experiment.add_line_source(
    wavelength=1.55 * um,
    position_0=(3 * um, 2 * um),
    position_1=(3 * um, 10 * um),
    amplitude=1,
)

# %%
# Save every fifth step. Positive and negative lobes show the instantaneous
# signed field. The line source has finite height, so its ends also diffract.
result = experiment.run(duration=75 * ureg.femtosecond, field_every=5)
result.plot_frame(colormap="RdBu_r", time=65 * ureg.femtosecond)
plt.show()

# %%
# To save the full sequence, run the following line locally.
#
# .. code-block:: python
#
#    animation = result.render_propagation(save_as="circle.gif", fps=20, skip_frame=1)
