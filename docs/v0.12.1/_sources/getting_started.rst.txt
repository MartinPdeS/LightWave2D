Your first field map and detector trace
=======================================

Send a short pulse across a dielectric circle. A downstream probe will record
the signed electric field at one cell, while occasional field frames show where
the pulse travels. Run the Python blocks below in order in one interpreter.

Install LightWave2D
-------------------

Install the released package with ``python -m pip install LightWave2D``.
To follow this guide against the APIs on ``master``, install the checkout in a
virtual environment. Building the native extensions requires a C++20 compiler,
CMake and OpenMP.

.. code-block:: bash

   git clone https://github.com/MartinPdeS/LightWave2D.git
   cd LightWave2D
   python -m pip install .
   cd ..

Define the domain
-----------------

:class:`~LightWave2D.grid.Grid` sets the physical extent, target cell spacing
and number of time steps. Use a length quantity even for small dimensions.
The grid calculates the time step and exposes it as ``grid.dt``.

.. literalinclude:: ../examples/detector/first_measurement.py
   :language: python
   :start-after: # Define the domain
   :end-before: # %%

Place the source, circle and probe
----------------------------------

Read positions as ``(x, y)``. The line source spans a vertical segment to the
left of the circle. The probe sits to its right. The pulse reaches its maximum
at 6 fs at the source. Its arrival at the probe occurs later. The absorbing
layer occupies the outer 12 cells (1.5 µm) at each edge.

.. literalinclude:: ../examples/detector/first_measurement.py
   :language: python
   :start-after: # Place the source, circle and probe
   :end-before: # %%

Call ``experiment.plot()`` to see the source and probe on opposite sides of the circle.

Record and inspect the run
--------------------------

.. literalinclude:: ../examples/detector/first_measurement.py
   :language: python
   :start-after: # Record the run
   :end-before: # %%

Each of the 30 frames contains 128 x samples and 64 y samples. The detector
keeps all 240 time samples. Field frame 20 corresponds to solver step 160
because recording begins at step zero. Plot that snapshot with:

.. code-block:: python

   result.plot_frame(frame_number=20)

For a comparison across runs, select a physical time instead. The title gives
the actual stored timestamp. Use ``quantity="ez"`` for the signed field or
``quantity="abs_ez"`` for its magnitude.

.. code-block:: python

   result.plot_frame(time=40 * ureg.femtosecond, quantity="abs_ez")

To see when the disturbance reaches the probe, plot its field against its own
timestamps. Negative values indicate the opposite electric-field direction.

.. literalinclude:: ../examples/detector/first_measurement.py
   :language: python
   :start-after: # Inspect the signed electric field

In this run the trace stays near zero for the first 30 fs and reaches its
first positive peak near 36 fs. Later peaks include waves that have taken
different paths. A single probe measures their combined field.

See the :doc:`rendered trace and downloadable script <gallery/detector/first_measurement>`.
To isolate the circle's contribution from the incident pulse, continue to
:doc:`measurements`.
