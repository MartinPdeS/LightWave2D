Examples by task
================

Start with :doc:`the first pulse measurement <gallery/detector/first_measurement>`.
Each gallery page includes the source code, its output and downloads for both
a Python script and a Jupyter notebook. For examples from a development
checkout, install that checkout as described in :doc:`getting_started`.

Design an experiment
--------------------

* :doc:`Inspect a shared material and an air hole <gallery/scattering/material_layout>`.
  Check the refractive index at known coordinates before launching a wave.
* :doc:`Compare pulse arrivals across three grids <gallery/detector/fixed_duration>`.
  Hold the physical duration fixed while the number of time steps changes.

Choose a measurement
--------------------

* :doc:`Record a probe without a field movie <gallery/detector/detector_only>`
  when a single time trace is enough.
* :doc:`Map amplitude and phase at two wavelengths <gallery/detector/two_wavelength_maps>`
  and compare a pixel with a Fourier sum of the probe signal.
* :doc:`Measure reflected and transmitted power <gallery/scattering/reference_flux>`
  with a reference run and a source-bandwidth check.
* :doc:`Reopen a field snapshot <gallery/detector/reopen_snapshot>`
  and match its timestamp to a separately sampled probe.

Follow a wave through a component
---------------------------------

* :doc:`Launch and measure two guided modes <gallery/extra/guided_mode_power>`.
  Compare the transverse profiles and the signed power on each side of the source.
* :doc:`Watch a convex lens focus a wave <gallery/extra/lens>` or
  :doc:`watch a bus waveguide excite a ring <gallery/extra/resonator>`.
  Both examples save the propagation as an animation.
* :doc:`Illuminate a circular inclusion <gallery/scattering/spherical>` or
  :doc:`an elliptical inclusion <gallery/scattering/ellipse>` to inspect scattering.

.. toctree::
   :maxdepth: 1

   gallery/scattering/index
   gallery/detector/index
   gallery/extra/index
