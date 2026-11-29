Using LightWave2D
=================

Start with the `first simulation <docs/source/getting_started.rst>`_ or run its
`Python script <docs/examples/detector/first_measurement.py>`_. It sends a pulse
past a dielectric circle and records 240 probe samples alongside 30 field
frames. Run the script with the package installed.

.. code-block:: bash

   python docs/examples/detector/first_measurement.py

Choose a guide
--------------

* `Design a simulation <docs/source/simulation_design.rst>`_ explains
  coordinate placement, physical dimensions, sources and absorbing boundaries.
* `Record and reopen results <docs/source/usage.rst>`_ covers detector-only
  runs, independent sampling rates and disk-backed field history.
* `Measure spectra and power <docs/source/measurements.rst>`_ compares a
  dielectric structure with an empty-domain reference.
* `Troubleshoot a result <docs/source/troubleshooting.rst>`_ covers field-axis
  order, boundary returns, missing frames and weak reference bins.

Runnable component examples
---------------------------

The `circular scatterer <docs/examples/scattering/spherical.py>`_,
`lens <docs/examples/extra/lens.py>`_ and
`ring resonator <docs/examples/extra/resonator.py>`_ scripts build their own
grids and save propagation animations. The
`detector-only example <docs/examples/detector/detector_only.py>`_ records
a time trace without allocating field frames.

For quantitative examples, compare the
`launched and measured power of two guided modes <docs/examples/extra/guided_mode_power.py>`_,
`reflection and transmission spectra <docs/examples/scattering/reference_flux.py>`_
or `field maps at two wavelengths <docs/examples/detector/two_wavelength_maps.py>`_.

For build requirements, test commands and contribution instructions, see the
`contributor guide <CONTRIBUTING.md>`_.
