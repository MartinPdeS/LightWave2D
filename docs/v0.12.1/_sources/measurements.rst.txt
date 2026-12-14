Spectra and power-flux monitors
-------------------------------

Start with the source, grid, and probe in :doc:`getting_started` for a point
measurement. The flux example below creates its own experiment.

From a time trace to a spectrum
-------------------------------

Point detector spectra return frequencies in Hz and complex, one-sided
electric-field amplitudes:

.. code-block:: python

   spectrum = result.trace(probe).spectrum(window="hann")
   frequency = spectrum.frequency
   amplitude = spectrum.amplitude

Supported windows are ``"hann"`` and ``"boxcar"``. Scaling compensates for the
window's coherent gain. At least two samples are needed (three for Hann).
The result uses coherent electric samples even if the detector's display data
was configured as magnitude-only.

The trace uses the sample times of this run. With N samples
at spacing Δt, adjacent frequency bins are separated by 1/(N Δt). Increasing
the recorded duration gives finer frequency spacing. Increasing the sampling
interval lowers the Nyquist frequency, 1/(2 Δt).

Measure reflected and transmitted power
---------------------------------------

A flux monitor integrates the signed Poynting flux along an axis-aligned line.
For a source propagating in positive x, place vertical monitors upstream and
downstream of the structure, outside sources and absorbing layers:

.. literalinclude:: ../examples/scattering/reference_flux.py
   :language: python
   :start-after: # Build the reference
   :end-before: # %%

.. literalinclude:: ../examples/scattering/reference_flux.py
   :language: python
   :start-after: # Measure the circle
   :end-before: # %%

.. literalinclude:: ../examples/scattering/reference_flux.py
   :language: python
   :start-after: # Run the sample
   :end-before: # %%

See the :doc:`reference powers and normalized spectra <gallery/scattering/reference_flux>`
for the resulting plots and downloadable script.

The upstream monitor points toward positive x. A returning wave carries
negative flux there, hence the minus sign in ``reflection``. The downstream
ratio compares the power crossing the same finite aperture with and without
the circle. Some scattered power can travel outside these two lines.

Reflection subtraction operates on electric and magnetic fields before forming
power. Field subtraction requires matching monitor geometry, sampling and normal. Use identical
run durations and spectral windows, and capture the complete pulse response.
The example sets ``cutoff=0.01`` to keep bins with reference power above 1%
of its peak magnitude. The default cutoff is 1e-6. Rejected bins return NaN. Normalization assumes the
reference monitor measures the intended incident flux; finite apertures and
unwanted boundary returns affect the interpretation.

``normal=1`` points along positive x for vertical monitors and positive y for
horizontal monitors; ``normal=-1`` reverses the sign. Endpoints are snapped to
grid cells and integrated with trapezoidal weights. Lines must be at least one
cell inside grid boundaries. The native solver centers H spatially on Ez and
averages adjacent electric time steps to align with H's half-step. Flux record
timestamps therefore equal detector timestamps minus half a solver time step.

``FluxRecord.data`` has shape ``(samples, line points, 2)``. Its last axis holds
the centered electric field and signed tangential magnetic field (``-Hy`` for
vertical lines, ``Hx`` for horizontal lines). Flux spectra report W/m per unit
out-of-plane length when source amplitudes represent V/m. They are Fourier-bin
powers, not a power spectral density; pulse spectra are most useful normalized
to a matching reference run.

Scattered power through a closed box
------------------------------------

Use ``add_flux_box(lower=..., upper=...)`` before the reference run. Place the
scatterer inside the box and keep all sources and absorbing layers outside.
The four lines use outward normals. The ``broadband`` method subtracts the
reference fields on each edge before integrating the scattered flux and
divides the sum by the upstream reference power. The returned
``spectrum.scattering`` is a dimensionless ratio for that illumination and
aperture. It includes backscatter, so adding it to reflection and transmission
would double count power. Omitting the box leaves this value as ``None``.
