Python API reference
====================

Create a :class:`~LightWave2D.grid.Grid`, pass it to
:class:`~LightWave2D.experiment.Experiment`, then keep the
:class:`~LightWave2D.result.SimulationResult` returned by
:meth:`~LightWave2D.experiment.Experiment.run`.

* Use :meth:`~LightWave2D.experiment.Experiment.add_circle` for a circular
  inclusion or :meth:`~LightWave2D.experiment.Experiment.add_waveguide` for
  a strip between two endpoints.
* Use :meth:`~LightWave2D.experiment.Experiment.add_line_source` for continuous
  illumination and :meth:`~LightWave2D.experiment.Experiment.add_line_pulse`
  for a Gaussian pulse.
* Register a :meth:`point detector <LightWave2D.experiment.Experiment.add_point_detector>`
  for a local field or a :meth:`flux monitor <LightWave2D.experiment.Experiment.add_flux_monitor>`
  for power through a line.

Configure an experiment
Native components and sources
------------------------------------------------

.. autoclass:: LightWave2D.experiment.Experiment
    :members:
    :show-inheritance:
    :inherited-members:


----


.. automodule:: LightWave2D.components
    :members:
    :show-inheritance:
    :inherited-members:


.. automodule:: LightWave2D.source
    :members:
    :show-inheritance:
    :inherited-members:


.. automodule:: LightWave2D.pml
    :members:
    :show-inheritance:
    :inherited-members:

Grid and coordinates
--------------------

.. autoclass:: LightWave2D.grid.Grid
    :members: field_mesh, get_coordinate

Measurements and run results
----------------------------

.. autoclass:: LightWave2D.result.DetectorTrace

.. autoclass:: LightWave2D.result.SimulationResult
    :members:

.. automodule:: LightWave2D.monitors
    :members:

Guided waves and spectral maps
------------------------------

See :doc:`guided_propagation` for a complete example.

.. autoclass:: LightWave2D.Material
    :members:

.. autoclass:: LightWave2D.guided_modes.GuidedMode

.. autoclass:: LightWave2D.field_maps.FieldMap
    :members: plot
