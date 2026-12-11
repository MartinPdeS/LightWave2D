"""
Watch a wave pass through a convex lens
=======================================

Illuminate a dielectric lens with a vertical line source and follow the field
past its exit surface. The incident wavefront spans the lens aperture. The
stored time window includes propagation from the source, through the glass
and into the region where the transmitted wavefront narrows.
"""

from TypedUnit import ureg
from LightWave2D import Material
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid

um = ureg.micrometer
grid = Grid(resolution=0.1 * um, size_x=24 * um, size_y=14 * um)
experiment = Experiment(grid=grid)
experiment.add_lens(
    position=(9 * um, 7 * um),
    curvature=6 * um,
    width=3 * um,
    material=Material(refractive_index=1.55),
)
experiment.add_line_source(
    position_0=(3 * um, 2 * um),
    position_1=(3 * um, 12 * um),
    wavelength=1.55 * um,
    amplitude=1,
)
experiment.add_pml(width="10%", sigma_max=5000 * ureg.siemens / ureg.meter)

# %%
experiment.plot()

# %%
# A 100 fs exposure lets light travel about 30 µm in vacuum. Inspect the field
# after it has crossed the lens. This is the instantaneous electric field;
# positive and negative lobes alternate as the optical phase evolves.
result = experiment.run(duration=100 * ureg.femtosecond, field_every=10)

# %%
result.plot_frame(time=85 * ureg.femtosecond)

# %%
# Animate every recorded frame. To estimate a focal position quantitatively,
# sample a wavelength-resolved field along the optical axis and compare it
# with an empty-domain run at the same illumination.
animation = result.render_propagation(
    skip_frame=1, enhance_contrast=2, save_as="lens.gif", fps=20
)
