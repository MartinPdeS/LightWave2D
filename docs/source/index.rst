LightWave2D documentation
=========================

LightWave2D simulates an out-of-plane electric field propagating through a
two-dimensional arrangement of dielectric components. You can watch a field
cross a lens, record the arrival of a pulse, or measure power through a line.

Start with :doc:`getting_started` to send a pulse past a dielectric circle
and read the signal at a probe. The example runs in memory and produces a
field map and a time trace.

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - What are you working on?
     - Where to look
   * - Placing a source or sizing a grid
     - :doc:`simulation_design` covers units, coordinates and spatial resolution.
   * - Choosing which samples to keep
     - :doc:`usage` explains field and detector sampling, memory and disk output.
   * - Measuring reflection or transmission
     - :doc:`measurements` walks through a reference run and signed flux calculation.
   * - Launching a guided mode
     - :doc:`guided_propagation` connects the mode profile, source power and wavelength-resolved field.
   * - Finding a runnable experiment
     - :doc:`gallery` groups scripts and notebooks by the question they answer.
   * - Looking up a parameter or return value
     - :doc:`code` lists the public classes and factory methods.
   * - Understanding a result that looks wrong
     - :doc:`troubleshooting` gives checks for placement, sampling and boundary returns.

.. toctree::
   :hidden:
   :maxdepth: 2

   First simulation <getting_started>
   Simulation design <simulation_design>
   Recording results <usage>
   Measurements <measurements>
   Guided propagation <guided_propagation>
   Examples <gallery>
   Troubleshooting <troubleshooting>
   Reference <reference>
