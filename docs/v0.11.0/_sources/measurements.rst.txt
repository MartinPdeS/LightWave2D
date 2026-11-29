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

.. code-block:: python

   from TypedUnit import ureg
   from LightWave2D.experiment import Experiment
   from LightWave2D.grid import Grid

   grid = Grid(resolution=0.125 * ureg.micrometer, size_x=20 * ureg.micrometer,
               size_y=12 * ureg.micrometer, n_steps=400, strict_positions=True)
   experiment = Experiment(grid=grid)
   experiment.add_line_pulse(
       position_0=("20%", "25%"), position_1=("20%", "75%"),
       amplitude=1.0, duration=2 * ureg.femtosecond, delay=6 * ureg.femtosecond,
   )
   experiment.add_pml(width="10%", sigma_max=5000 * ureg.siemens / ureg.meter)
   upstream = experiment.add_flux_monitor(
       position_0=("30%", "20%"), position_1=("30%", "80%"), normal=1
   )
   downstream = experiment.add_flux_monitor(
       position_0=("80%", "20%"), position_1=("80%", "80%"), normal=1
   )
   reference = experiment.run(store_fields=False, detector_every=1)

   # Add the structure of interest, keeping source and monitor settings fixed.
   experiment.add_circle(
       position=("55%", "50%"), radius=1 * ureg.micrometer, epsilon_r=4
   )
   sample = experiment.run(store_fields=False, detector_every=1)

   incident = reference.flux_record(upstream).spectrum(window="boxcar")
   reflected = sample.flux_record(upstream).spectrum(
       window="boxcar", subtract=reference.flux_record(upstream)
   )
   reflection = -reflected.normalized(incident)
   transmission = sample.flux_record(downstream).spectrum(window="boxcar").normalized(
       reference.flux_record(downstream).spectrum(window="boxcar")
   )

The upstream monitor points toward positive x. A returning wave carries
negative flux there, hence the minus sign in ``reflection``. The downstream
ratio compares the power crossing the same finite aperture with and without
the circle. Some scattered power can travel outside these two lines.

Reflection subtraction operates on electric and magnetic fields before forming
power. Field subtraction requires matching monitor geometry, sampling and normal. Use identical
run durations and spectral windows, and capture the complete pulse response.
Weak reference bins (below ``cutoff=1e-6`` times the largest absolute reference
power) return NaN instead of unstable ratios. Normalization assumes the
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
