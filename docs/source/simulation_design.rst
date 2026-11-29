Designing a simulation
======================

Grid and resolution
-------------------

``Grid`` derives the time step from the two-dimensional Courant limit. Choose
the spatial resolution to represent both the smallest geometric feature and the
shortest wavelength in the medium. Confirm convergence by repeating the same
measurement on a finer grid; do not rely on a single resolution.

The field samples span ``0`` through ``size_x - dx`` or ``size_y - dy`` along each axis.
The position names ``left``/``right`` and ``bottom``/``top`` therefore always
resolve to valid field indexes.

Use ``Grid(..., strict_positions=True)`` to report out-of-range coordinates
when placing detectors, sources, and components. By default the grid clips
them to the nearest boundary sample. Strict placement checks the supplied
coordinates. Extended shapes may still intersect the boundary.

For a rectangular domain, use the field-aligned meshes when indexing a frame:

.. code-block:: python

   from TypedUnit import ureg
   from LightWave2D.grid import Grid

   grid = Grid(resolution=1 * ureg.micrometer, size_x=8 * ureg.micrometer,
               size_y=5 * ureg.micrometer, strict_positions=True)
   x, y = grid.field_mesh
   assert x.shape == y.shape == (8, 5)
   assert x[6, 2] == grid.x_stamp[6]
   assert y[6, 2] == grid.y_stamp[2]

Each coordinate pair locates ``result.Ez_t[frame, x_index, y_index]``.
The existing ``grid.x_mesh`` and ``grid.y_mesh`` use plotting order ``(ny, nx)``.

Sources
-------

Use :meth:`Experiment.add_point_source <LightWave2D.experiment.Experiment.add_point_source>`
or :meth:`Experiment.add_line_source <LightWave2D.experiment.Experiment.add_line_source>`
for monochromatic excitation. Use ``add_point_pulse`` or ``add_line_pulse``
for a Gaussian time-domain pulse and broad spectral content. Keep sources away
from material interfaces and absorbing boundaries unless the boundary behavior
itself is being studied.

Materials and boundaries
------------------------

Components set relative permittivity inside their geometry. Add a PML for open
simulations and reserve enough cells between a source or scatterer and the PML
for the desired near field. Verify the setup with ``experiment.plot()`` before
running a long job.

Measurements
------------

Add a point detector before running the experiment. Retrieve its signed field
and physical sample times together with ``trace = result.trace(detector)``.
Use ``trace.ez`` and ``trace.time`` for a time-domain measurement.
