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
for a continuous wave. A scalar wavelength and amplitude define one frequency.
For multiple frequencies, supply one amplitude per vacuum wavelength. Use ``add_point_pulse`` or ``add_line_pulse``
for a Gaussian time-domain pulse and broad spectral content. Keep sources away
from material interfaces and absorbing boundaries unless the boundary behavior
itself is being studied.

Materials and boundaries
------------------------

Components set relative permittivity inside their geometry. For open
boundaries, start with ``experiment.add_cpml(thickness=20)`` and leave room
for the near field between the scatterer and the absorbing strips. Keep
sources and probes outside the strips. Use :doc:`the echo benchmark
<gallery/validation/boundary_echo>` to check the return at a probe.

The geometry arguments describe lengths in the plane:

.. list-table::
   :header-rows: 1
   :widths: 24 36 40

   * - Component
     - Dimensions
     - Placement
   * - Circle, square, triangle
     - Radius or side length
     - A single position locates the center.
   * - Ellipse
     - Full width and full height
     - Rotation is in degrees about its center.
   * - Waveguide
     - Width across the guide
     - Two endpoints define the centerline.
   * - Ring resonator
     - Inner radius and radial width
     - The outer radius is their sum.
   * - Lens
     - Radius of curvature and center thickness (width)
     - Two intersecting circular masks form the lens.
   * - Grating
     - Period, duty cycle and number of periods
     - The position marks the start of the first period.

Measurements
------------

Add a point detector before running the experiment. Retrieve its signed field
and physical sample times together with ``trace = result.trace(detector)``.
Use ``trace.ez`` and ``trace.time`` for a time-domain measurement.

Before running the solver, :doc:`check the material at selected grid cells <gallery/scattering/material_layout>`.
When refining the grid, :doc:`compare pulse arrivals at fixed duration <gallery/detector/fixed_duration>`
so each probe observes the same physical time window.
