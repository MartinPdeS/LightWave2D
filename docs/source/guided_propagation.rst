Launch and map a guided mode
============================

This example launches the fundamental Ez mode of a straight dielectric strip
toward positive x. It records the complex field near the guide at the launch
wavelength and measures the power crossing a downstream line.

Define the guide and its source
-------------------------------

.. code-block:: python

   from TypedUnit import ureg
   from LightWave2D import Material
   from LightWave2D.experiment import Experiment
   from LightWave2D.grid import Grid

   um = ureg.micrometer
   grid = Grid(resolution=0.05 * um, size_x=24 * um, size_y=8 * um)
   experiment = Experiment(grid=grid)
   glass = Material(refractive_index=1.6)
   experiment.add_waveguide(position_0=("left", "center"), position_1=("right", "center"),
                            width=1 * um, material=glass)
   experiment.add_pml(width="10%", sigma_max=5000 * ureg.siemens / ureg.meter)
   wavelength = 1.55 * um
   source = experiment.add_guided_mode_source(
       position_0=("25%", "15%"), position_1=("25%", "85%"),
       wavelength=wavelength, mode_index=0, direction=1, power=2 * ureg.watt / ureg.meter,
   )

A vertical cross-section launches along x and a horizontal one along y.
Set the endpoints far enough into the cladding for the mode to decay there.
The transverse solve uses zero Ez at the endpoints, a locally uniform,
lossless guide, and the actual Yee spacings. The fundamental has index zero.
A higher index selects a higher-order bound mode if one exists.

The source applies electric and magnetic corrections on staggered grid lines.
Its continuous sinusoid starts at the beginning of the run. Power specifies
the incident traveling mode in W/m of out-of-plane length. Startup transients,
reflections and a finite monitor aperture affect a downstream measurement.
Use a straight-guide reference and a settled time interval when measuring
insertion loss. For background on equivalent-current excitation, see
`the Meep eigenmode source tutorial <https://meep.readthedocs.io/en/stable/Python_Tutorials/Eigenmode_Source/>`_.

Record a spatial phasor
-----------------------

.. code-block:: python

   region = experiment.add_field_monitor(
       wavelengths=wavelength, position_0=("30%", "20%"), position_1=("75%", "80%"),
   )
   output = experiment.add_flux_monitor(position_0=("65%", "15%"), position_1=("65%", "85%"))
   result = experiment.run(duration=100 * ureg.femtosecond, store_fields=False)
   mode = result.guided_mode(source)
   field = result.field_map(region)
   field.plot(wavelength=wavelength, quantity="amplitude")
   field.plot(wavelength=wavelength, quantity="phase")
   flux = result.flux_record(output)

Inspect ``mode.effective_index`` and ``mode.ez`` for the incident profile.
``field.ez[k, i, j]`` is a complex electric-field phasor at
``field.wavelengths[k]``, ``field.x[i]``, ``field.y[j]``. To record several
wavelengths, supply a quantity array such as ``[1.31, 1.55] * um``. Each
frequency must lie strictly below the solver Nyquist frequency.

Every solver step contributes to the map, independent of field and detector
recording intervals. For N electric samples it accumulates
:math:`(2/N)\sum_n E_z(t_n)\exp(-i\omega t_n)` over the full run. A cosine
at an exact positive Fourier bin has its peak amplitude and phase in this
convention. A finite window includes startup transients and spectral leakage.
Each wavelength needs one complex128 value (16 bytes) per selected grid cell.

Choosing a physical run duration
--------------------------------

``duration`` overrides the grid step count for one call. The solver includes
time zero and the first time step that reaches the requested duration. For
example, a duration of 4.3 steps runs through step five. The grid's default
timestamps and the Courant step stay fixed. Use the timestamps on the result
for comparisons across grids. Field or detector decimation can omit the last
solver step from the respective output.

Compare :doc:`two mode profiles and their measured launch powers <gallery/extra/guided_mode_power>`,
or follow :doc:`the two-wavelength map example <gallery/detector/two_wavelength_maps>`
to verify a field phasor against a sampled time trace.
