Examples and benchmarks
=======================

Start with :doc:`a pulse crossing a dielectric circle <gallery/detector/first_measurement>`.
You will build the geometry, record a field map and find the pulse in a detector
trace. Every example includes a Python script and a Jupyter notebook.

.. grid:: 1 1 2 2
   :gutter: 3

   .. grid-item-card:: Detectors and field maps
      :link: /gallery/detector/index
      :link-type: doc
      :img-top: /gallery/detector/images/sphx_glr_source_detector_001.png
      :class-card: example-preview

      Match a detector to a pixel, choose a sampling interval and recover
      two wavelengths without storing a time series at every cell.

   .. grid-item-card:: Materials and scattering
      :link: /gallery/scattering/index
      :link-type: doc
      :img-top: /gallery/scattering/images/sphx_glr_ellipse_001.png
      :class-card: example-preview

      Rotate an ellipse, isolate the scattered field or measure power
      flowing out of a closed contour.

   .. grid-item-card:: Optical components
      :link: /gallery/extra/index
      :link-type: doc
      :img-top: /gallery/extra/images/sphx_glr_waveguide_001.png
      :class-card: example-preview

      Compare guided modes, follow a wave through a lens and examine
      coupling between a straight waveguide and a ring.

   .. grid-item-card:: Validation benchmarks
      :link: /gallery/validation/index
      :link-type: doc
      :img-top: /gallery/validation/images/sphx_glr_fresnel_001.png
      :class-card: example-preview

      Compare reflection with Fresnel theory and measure the echo left
      by an absorbing boundary. Both benchmarks check numerical tolerances.

Choose a measurement
--------------------

.. list-table::
   :header-rows: 1
   :widths: 34 36 30

   * - Question
     - Example
     - What to check
   * - When does the pulse arrive?
     - :doc:`Fixed physical duration <gallery/detector/fixed_duration>`
     - Peak time in femtoseconds
   * - Is the detector recording often enough?
     - :doc:`Sampling and aliasing <gallery/detector/detector_only>`
     - Samples per optical cycle
   * - What did the inclusion change?
     - :doc:`Subtract the incident pulse <gallery/scattering/spherical_pulse>`
     - Signed field difference
   * - How much power returns?
     - :doc:`Broadband flux <gallery/scattering/reference_flux>`
     - Reference power in each bin
   * - Is power traveling in the intended direction?
     - :doc:`Guided power <gallery/extra/guided_mode_power>`
     - Signed flux on both sides
   * - Does refining the mesh help?
     - :doc:`Fresnel benchmark <gallery/validation/fresnel>`
     - Error on two grids

Use the :doc:`installation guide <getting_started>` for a development
checkout. The :doc:`validation report <validation>` gives the numerical
results from the solver used to build this documentation.

.. toctree::
   :hidden:
   :maxdepth: 2

   /gallery/detector/index
   /gallery/scattering/index
   /gallery/extra/index
   /gallery/validation/index
