Recording and reopening results
===============================

These recipes use a configured experiment such as the one in :doc:`getting_started`.
Each call to ``run()`` starts a fresh simulation from the configured sources and materials.

Recording fields and detectors
------------------------------

By default, :meth:`~LightWave2D.experiment.Experiment.run` stores every field
frame. This is convenient for animations, but it uses
``n_steps * n_x * n_y * 8`` bytes for the electric-field history.

For example, 1,000 steps on a 400 by 200 grid use 640 MB for field history
alone. Recording every tenth field uses 64 MB. The solver still advances all
1,000 steps. Recording starts at step 0, so for 101 steps at an interval of 10
the last stored frame is step 100.

Choose the recording cadence for the output you need:

.. code-block:: python

   detector = experiment.add_point_detector(position=("80%", "center"))

   # Keep every tenth field frame and sample detectors at every step.
   result = experiment.run(field_every=10)
   result.plot_frame(-1)

   # Record detectors and flux monitors at every step with no field history.
   signals = experiment.run(store_fields=False)
   trace = signals.trace(detector)

   # Sample fields, detectors, and flux monitors once per ten solver steps.
   sparse = experiment.run(store_every=10)

Field plotting and animation require ``store_fields=True``. A detector trace
pairs signed electric field samples with their physical timestamps, independent
of the field-frame cadence.

Keeping results from multiple runs
----------------------------------

``run()`` returns a :class:`~LightWave2D.result.SimulationResult`. Keep this
object to compare runs without copying the full field history yourself:

.. code-block:: python

   first = experiment.run(store_every=5)
   second = experiment.run(store_fields=False)
   first.plot_frame(-1)
   animation = first.render_propagation(skip_frame=1, show=False)
   trace = second.trace(detector)
   signals = trace.ez
   times = trace.time

.. list-table:: Arrays on one result
   :header-rows: 1
   :widths: 27 35 38

   * - Output
     - Axes in array order
     - Physical time coordinate
   * - ``result.Ez_t``
     - (field frames, x, y)
     - ``result.recorded_time_stamp``
   * - ``result.detector_data``
     - (detector samples, detectors in insertion order)
     - ``result.detector_time_stamp``
   * - ``result.flux[i].data``
     - (monitor samples, line points, field components)
     - ``result.flux[i].time_stamp``

Each run owns its output arrays. Timestamps carry units. Arrays remain
editable, and geometry overlays reference the configured objects. Detector-only
results have ``Ez_t = None``.

Existing ``experiment.Ez_t``, ``experiment.recorded_time_stamp``, plotting
methods, and ``detector.data`` still refer to the latest successful run.

Independent sampling and disk recording
---------------------------------------

``field_every`` and ``detector_every`` override ``store_every`` independently.
Point detectors and flux monitors share ``detector_every``. For dense detector
signals with sparse field frames:

.. code-block:: python

   result = experiment.run(field_every=20, detector_every=1)
   field_times = result.recorded_time_stamp
   detector_times = result.detector_time_stamp

Decimation does not apply an anti-aliasing filter. Choose the detector cadence
to resolve the highest frequency of interest; use every step when unsure.

To write field frames directly to disk:

.. code-block:: python

   from LightWave2D.result import SimulationResult

   result = experiment.run(
       field_every=20, detector_every=1, field_path="fields.npy"
   )
   reopened = SimulationResult.load_fields("fields.npy")
   reopened.plot_frame(-1)

The solver writes into a NumPy memory map, avoiding an in-memory allocation
of the entire field history. The operating system manages disk caching.
``fields.npy.metadata.npz`` stores SI coordinates and field timestamps;
it is written after successful integration and flushing. Missing metadata
indicates an incomplete recording. Existing output files are never overwritten.
Both files are needed to reopen a result. This format stores field history,
not detector signals, flux records, or geometry overlays. Animation color-limit
calculation scans one frame at a time to avoid a full-history temporary array.

For frequency spectra and flux normalization, see :doc:`measurements`.

The :doc:`disk-backed snapshot example <gallery/detector/reopen_snapshot>`
reopens a recording, selects the frame nearest a physical time and compares
its field with the original. To record frequency components throughout a
region, see :doc:`the two-wavelength example <gallery/detector/two_wavelength_maps>`.
