Troubleshooting a simulation
============================

The field plot is rotated relative to my array
----------------------------------------------

A frame has shape ``(nx, ny)`` and ``frame[i, j]`` is at
``(grid.x_stamp[i], grid.y_stamp[j])``. For Matplotlib with one-dimensional
coordinate axes, pass the transpose. Starting from :doc:`getting_started`:

.. code-block:: python

   import matplotlib.pyplot as plt

   frame = result.Ez_t[-1]
   figure, axes = plt.subplots()
   image = axes.pcolormesh(grid.x_stamp.to("micrometer").magnitude,
                          grid.y_stamp.to("micrometer").magnitude, frame.T)
   axes.set(xlabel="x (µm)", ylabel="y (µm)", aspect="equal")
   figure.colorbar(image, ax=axes, label="Signed electric field (solver units)")
   plt.show()

For array calculations, ``x, y = grid.field_mesh`` returns two coordinate
arrays in the same order as the frame. A rectangular grid makes a mistaken
transpose easier to catch.

A probe signal has the wrong length or seems to change after a rerun
--------------------------------------------------------------------

Use ``trace = result.trace(probe)`` and plot ``trace.ez`` against ``trace.time``.
Field frames use ``result.recorded_time_stamp``. Point detectors use
``result.detector_time_stamp``. The lengths differ when the two recording
intervals differ. The detector object's ``data`` attribute refers to the latest
run. Keep the result object to revisit a previous run.

A field plot reports that no field history was stored
-----------------------------------------------------

A detector-only run keeps time traces and flux records. To inspect the field
during the same measurement, rerun with ``field_every=10`` and omit
``store_fields=False``. To inspect just the layout, call ``experiment.plot()``
before solving. See :doc:`usage` for larger field histories.

The probe is on the boundary or records no arriving pulse
---------------------------------------------------------

Inspect the sampled cell with
``grid.get_coordinate(x="75%", y="center")``. Its ``x_index`` and ``y_index``
locate the probe in a field frame. The rightmost sample is at
``grid.x_stamp[-1]``, one cell short of the full x extent. Use
``strict_positions=True`` on the grid to catch out-of-range inputs.
Check that the probe is outside the absorbing layer and that the simulated
duration includes the source delay and the propagation time to the probe.

A spectrum has unexpected peaks or gaps
---------------------------------------

Use ``detector_every=1`` to check for aliasing caused by decimation. Inspect
the trace for a pulse truncated by the end of the run or for a second arrival
from a boundary. Increase the run duration if adjacent frequency bins are too
far apart. In normalized flux spectra, NaN marks bins where the reference
power is too weak for the selected cutoff. Inspect the reference power in
those bins before interpreting the ratio. See :doc:`measurements`.

Reopening a field recording fails
---------------------------------

Keep the ``.npy`` field file and its ``.npy.metadata.npz`` companion together
under their original base name. The solver writes the metadata on completion.
A new run requires an unused output path. For a completed recording use
``SimulationResult.load_fields(path)`` to reopen the fields read-only.

Phase jumps between neighboring pixels
--------------------------------------

Inspect the amplitude at those pixels first. Phase is poorly determined near
a field null. A jump of nearly a full turn can also come from wrapping the
phase into the interval from minus pi to pi. The
:doc:`two-wavelength example <gallery/detector/two_wavelength_maps>` plots
amplitude alongside phase and checks the Fourier sign against an independent time trace.
