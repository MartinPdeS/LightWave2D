LightWave2D
===========

.. image:: https://raw.githubusercontent.com/MartinPdeS/LightWave2D/HEAD/docs/source/_static/logo-readme.png
   :alt: LightWave2D logo
   :width: 100%

A package for finite-difference time-domain simulation of light propagation.

|mps-pypi| |mps-downloads| |mps-pypi-release|

|mps-conda| |mps-conda-downloads| |mps-conda-release|

Set the grid, material boundaries, source, and absorbing layers to model propagation
of an electromagnetic pulse in two dimensions. The circular-scatterer example shows
the incident and scattered waves evolving together.

See the `usage guide <https://github.com/MartinPdeS/LightWave2D/blob/HEAD/USAGE.rst>`__ for further examples and implementation details.

|mps-docs| |mps-python|

Installation
------------

Requires Python ``>=3.10``.

**PyPI**

.. code-block:: bash

   python -m pip install LightWave2D

**Conda · martinpdes channel**

.. code-block:: bash

   conda install -c martinpdes lightwave2d

Scatter a wave from a circular inclusion
----------------------------------------

This example demonstrates the setup and execution of a circular scatterer experiment using LightWave2D.
We will define the simulation grid, add a circular scatterer and a line source, apply a perfectly matched layer (PML), run the simulation, and visualize the results.

.. code-block:: python

   # %%
   from LightWave2D.grid import Grid
   from LightWave2D.experiment import Experiment
   from LightWave2D import colormaps
   from TypedUnit import ureg

   grid = Grid(
       resolution=0.03 * ureg.micrometer,
       size_x=32 * ureg.micrometer,
       size_y=20 * ureg.micrometer,
       n_steps=500,
   )

   experiment = Experiment(grid=grid)

   scatterer = experiment.add_circle(
       position=("30%", "50%"),  # Center position of the scatterer
       epsilon_r=1.5,  # Relative permittivity of the scatterer
       radius=3 * ureg.micrometer,
       sigma=0 * (ureg.siemens / ureg.meter),  # Conductivity of the scatterer
   )

   source = experiment.add_line_source(
       wavelength=1550 * ureg.nanometer,
       position_0=("10%", "80%"),  # Starting position of the source
       position_1=("10%", "20%"),  # Ending position of the source
       amplitude=10,  # Amplitude of the source
   )

   experiment.add_pml(
       order=1,  # Order of the PML polynomial profile
       width="10%",  # Width of the PML region as a percentage of grid size
       sigma_max=5000 * (ureg.siemens / ureg.meter),  # Maximum conductivity for the PML
   )

   # %%
   experiment.plot()

   # %%
   result = experiment.run(field_every=5)

   # %%
   # Render an animation of the field propagation over time
   animation = result.render_propagation(
       skip_frame=1,  # Animate every stored field frame
       colormap=colormaps.polytechnique_blue_black_red,  # Colormap for the animation
       enhance_contrast=3,  # Enhance contrast for better visualization
       save_as="./circular_scatterer.gif",  # Save the animation as a GIF file
       fps=30,
   )

.. figure:: https://raw.githubusercontent.com/MartinPdeS/LightWave2D/HEAD/docs/images/spherical_scatterer.gif

   Time evolution of the field around a circular scatterer.

`View the example source <https://github.com/MartinPdeS/LightWave2D/blob/HEAD/docs/examples/scattering/spherical.py>`__.

Documentation
-------------

Use the `LightWave2D documentation <https://martinpdes.github.io/LightWave2D/>`__ to work through
examples and look up the inputs and return values of individual functions.

Contributing
------------

|mps-ci| |mps-coverage|

For an editable source installation:

.. code-block:: bash

   git clone https://github.com/MartinPdeS/LightWave2D.git
   cd LightWave2D
   python -m pip install -e .

For development setup, tests, and pull requests, see the `contributing guide <https://github.com/MartinPdeS/LightWave2D/blob/HEAD/CONTRIBUTING.md>`__.

Contact
-------

For questions, contact `Martin Poinsinet de Sivry-Houle <mailto:martin.poinsinet.de.sivry@gmail.com?subject=LightWave2D>`__.

License
-------

Read the `LightWave2D license <https://github.com/MartinPdeS/LightWave2D/blob/HEAD/LICENSE>`__.

.. |mps-python| image:: https://img.shields.io/pypi/pyversions/lightwave2d.svg?style=flat&labelColor=282D35&logoColor=white&label=Python&logo=python&color=505E70
   :height: 22px
   :alt: Supported Python versions
   :target: https://pypi.org/project/lightwave2d/

.. |mps-pypi| image:: https://img.shields.io/pypi/v/lightwave2d.svg?style=flat&labelColor=282D35&logoColor=white&label=PyPI&logo=pypi&color=23679C
   :width: 110px
   :height: 22px
   :alt: PyPI version
   :target: https://pypi.org/project/lightwave2d/

.. |mps-downloads| image:: https://img.shields.io/badge/dynamic/xml?url=https%3A%2F%2Fpepy.tech%2Fbadge%2Flightwave2d&query=%28%2F%2F%2A%5Blocal-name%28%29%3D%27text%27%5D%29%5Blast%28%29%5D%2Ftext%28%29&style=flat&labelColor=282D35&logoColor=white&label=Total+downloads&logo=simpleanalytics&color=23679C
   :width: 165px
   :height: 22px
   :alt: Total PyPI downloads
   :target: https://pepy.tech/projects/lightwave2d

.. |mps-pypi-release| image:: https://img.shields.io/badge/dynamic/xml?url=https%3A%2F%2Fpypi.org%2Frss%2Fproject%2Flightwave2d%2Freleases.xml&query=substring%28%2Frss%2Fchannel%2Fitem%5B1%5D%2FpubDate%2C+6%2C+11%29&style=flat&labelColor=282D35&logoColor=white&label=Released&logo=pypi&color=23679C
   :width: 167px
   :height: 22px
   :alt: Latest PyPI release date
   :target: https://pypi.org/project/lightwave2d/#history

.. |mps-docs| image:: https://img.shields.io/github/actions/workflow/status/MartinPdeS/LightWave2D/deploy_documentation.yml?style=flat&labelColor=282D35&logoColor=white&label=Docs&logo=readthedocs
   :height: 22px
   :alt: Documentation
   :target: https://martinpdes.github.io/LightWave2D/

.. |mps-ci| image:: https://img.shields.io/github/actions/workflow/status/MartinPdeS/LightWave2D/tests.yml?style=flat&labelColor=282D35&logoColor=white&label=Tests&logo=githubactions
   :height: 22px
   :alt: Tests
   :target: https://github.com/MartinPdeS/LightWave2D/actions/workflows/tests.yml

.. |mps-coverage| image:: https://img.shields.io/badge/dynamic/xml?url=https%3A%2F%2Fraw.githubusercontent.com%2FMartinPdeS%2FLightWave2D%2Fpython-coverage-comment-action-data%2Fbadge.svg&query=%28%2F%2F%2A%5Blocal-name%28%29%3D%27text%27%5D%29%5Blast%28%29%5D%2Ftext%28%29&style=flat&labelColor=282D35&logoColor=white&label=Coverage&logo=codecov&color=505E70
   :height: 22px
   :alt: Test coverage
   :target: https://htmlpreview.github.io/?https://github.com/MartinPdeS/LightWave2D/blob/python-coverage-comment-action-data/htmlcov/index.html

.. |mps-conda| image:: https://img.shields.io/conda/vn/martinpdes/lightwave2d?style=flat&labelColor=282D35&logoColor=white&label=Conda&logo=anaconda&color=286A50
   :width: 110px
   :height: 22px
   :alt: Conda version
   :target: https://anaconda.org/martinpdes/lightwave2d

.. |mps-conda-downloads| image:: https://img.shields.io/conda/dn/martinpdes/lightwave2d?style=flat&labelColor=282D35&logoColor=white&label=Total+downloads&logo=simpleanalytics&color=286A50
   :width: 165px
   :height: 22px
   :alt: Total Conda downloads
   :target: https://anaconda.org/martinpdes/lightwave2d

.. |mps-conda-release| image:: https://img.shields.io/badge/dynamic/xml?url=https%3A%2F%2Fanaconda.org%2Fmartinpdes%2Flightwave2d%2Fbadges%2Flatest_release_date.svg&query=%28%2F%2F%2A%5Blocal-name%28%29%3D%27text%27%5D%29%5Blast%28%29%5D%2Ftext%28%29&style=flat&labelColor=282D35&logoColor=white&label=Released&logo=anaconda&color=286A50
   :width: 167px
   :height: 22px
   :alt: Latest Conda release date
   :target: https://anaconda.org/martinpdes/lightwave2d
