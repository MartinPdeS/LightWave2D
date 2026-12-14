LightWave2D
===========

.. image:: https://raw.githubusercontent.com/MartinPdeS/LightWave2D/HEAD/docs/images/logo-light.svg#gh-light-mode-only
   :alt: LightWave2D logo
   :width: 100%

.. image:: https://raw.githubusercontent.com/MartinPdeS/LightWave2D/HEAD/docs/images/logo-dark.svg#gh-dark-mode-only
   :alt: LightWave2D logo
   :width: 100%

A package for finite-difference time-domain simulation of light propagation.

|mps-pypi| |mps-downloads| |mps-pypi-release|

|mps-conda| |mps-conda-downloads| |mps-conda-release|

Set the grid, material boundaries, source, and absorbing layers to model propagation
of an electromagnetic wave in two dimensions. The circular-scatterer example shows
how the wavefront changes as it crosses a dielectric inclusion.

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

A 1.55 µm wave enters a circle with refractive index 1.5. Look for closer
wavefronts inside the glass and a curved wavefront beyond the exit surface.

.. code-block:: python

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
