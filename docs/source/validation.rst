Numerical validation
====================

The documentation build runs these tests against the installed solver.
A value outside tolerance stops the build. Reproduce the table from the
checkout with ``python tools/validation_report.py``.

.. numerical-results

What the tests measure
----------------------

The planar pulse uses normalized units with vacuum wave speed, permittivity
and permeability equal to one. The Gaussian field peaks at time 24 with
a 1/e half-width of 6. The time step is half the cell spacing.

* Speed comes from the arrival-time difference between probes 10 units apart.
* Signed field amplitudes are compared with the Fresnel coefficients at
  normal incidence from index 1 into index 2.
* The pulse root mean square error compares the recorded waveform with a
  translated Gaussian after 90 units of propagation. The fine grid halves
  the spacing at fixed physical duration.
* The CPML test places the source at 180 and the probe at 200 on an axis
  ending at 259. Before time 100, subtraction of a bare-wall run isolates
  early returns. From 100 to 179.5 the peak residual field is measured
  directly. The larger peak is divided by the bare-wall echo amplitude.
  The tolerance of 0.001 corresponds to −60 dB in field amplitude.

These bounds apply to the stated pulse, grid and incidence. Repeat the
boundary check for oblique waves, different media and longer simulations.
See :doc:`theory` for the update scheme and :doc:`measurements` for flux ratios.

Run the benchmarks in physical units
------------------------------------

The examples below exercise source placement, material geometry, detector
sampling and unit conversion through the public Python API. The table above
uses normalized inputs at the native solver boundary.

* :doc:`Fresnel reflection <gallery/validation/fresnel>` compares five
  refractive indices on two grids. The maximum absolute field-ratio error
  must stay below 0.03 and drop by more than half after refinement.
* :doc:`Boundary echo <gallery/validation/boundary_echo>` tests a pulse
  traveling toward the left wall. It checks the incident signal before
  measuring the late echo relative to the bare wall.
