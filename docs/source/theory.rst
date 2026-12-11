Fields, materials and numerical accuracy
========================================

Polarization and field updates
------------------------------

The model has two spatial coordinates, x and y. The electric field points out
of the plane (Ez), and the magnetic field has in-plane components (Hx, Hy).
A circle on this grid describes a cross-section invariant along z. A comparison
with a three-dimensional sphere would require a different physical model.

In a source-free, lossless, nonmagnetic region the equations reduce to

.. math::

   \partial_t H_x &= -\mu_0^{-1}\,\partial_y E_z, \\
   \partial_t H_y &=  \mu_0^{-1}\,\partial_x E_z, \\
   \partial_t E_z &= (\epsilon_0\epsilon_r)^{-1}
                       (\partial_x H_y - \partial_y H_x).

The solver advances the magnetic and electric fields with staggered
finite differences. Sources add their excitation to Ez at the selected
cells. Field frames and point probes record Ez after this update. A flux
monitor also uses the magnetic field. It averages neighboring magnetic samples
in space and consecutive electric samples in time so they describe a common
location and half-step. Its timestamps therefore precede the corresponding
point-probe timestamps by half a solver time step.

Cell size, time step and duration
---------------------------------

The grid takes the integer part of each physical dimension divided by the
requested resolution to obtain the cell counts. It then divides each full
dimension by its cell count to obtain the actual spacings, dx and dy. For a
domain that does not divide evenly, inspect ``grid.dx`` and ``grid.dy``.

The vacuum Courant time step is

.. math::

   \Delta t = \frac{1}{c\sqrt{\Delta x^{-2}+\Delta y^{-2}}}.

With N steps, timestamps run from zero through (N − 1) Δt. On a finer grid,
the same step count covers a shorter physical time. Increase the step count
when comparing pulse arrival times or spectra across resolutions.

Material masks and interfaces
-----------------------------

The background has relative permittivity one. Each component selects grid
samples inside its geometry and writes its relative permittivity and
conductivity there. Later components set the values where masks overlap.
A curved interface therefore changes in discrete steps as the grid is refined.
In a lossless nonmagnetic material, the local wavelength is the vacuum
wavelength divided by the square root of the relative permittivity.

Use ``experiment.add_cpml(thickness=20)`` for a convolutional perfectly
matched layer on all four edges. Thickness counts cells per edge. Each
direction has a separate convolution history for the electric and magnetic
curl terms, sampled at the staggered field positions. The layer uses cubic
grading, a frequency shift and unit stretching factor. Keep the source,
probes and scattering structures in the interior. Increase the thickness
and compare the observable of interest to check convergence.
See :doc:`validation` for measured normal-incidence returns.

The older ``add_pml()`` boundary layer grades the conductivity toward the edges. Its width is a
percentage of each axis, so a rectangular domain can have different physical
layer thicknesses along x and y. Components that extend into the layer can
overwrite its conductivity within their masks.

Check a numerical prediction
----------------------------

* **Pulse speed.** In a vacuum reference run, record the same pulse at two
  separated probes. Divide their separation by the difference in arrival
  times. Use the same pulse feature at both probes and exclude later returns.
* **Normal incidence.** For a lossless planar interface from refractive index
  1 to 2, the electric-field reflection amplitude is −1/3. The reflected
  power fraction is 1/9. The repository's plane-wave regression tests use
  this distinction when comparing a field trace and a flux spectrum.
* **Boundary return.** Run the empty domain, then change the distance to the
  boundary or its layer thickness. A delayed feature that moves when the
  boundary moves can contaminate a measurement. In the repository's graded
  boundary pulse test, the acceptance threshold is 30% of the bare-boundary
  return amplitude for that particular setup.
* **Mesh convergence.** Repeat the measurement with smaller cells while
  keeping the physical geometry, source waveform and observation time fixed.
  Compare the quantity you intend to report, such as pulse arrival time or
  reflected power over a frequency band.

See :doc:`simulation_design` for placement and :doc:`measurements` for the
reference subtraction and flux sign conventions used in a two-run experiment.
