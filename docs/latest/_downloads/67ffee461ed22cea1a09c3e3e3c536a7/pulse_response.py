"""
Compare a pulse and its spectrum at one probe
=============================================

A downstream probe receives waves passing through and around a dielectric
circle. Compare the signed waveform and the magnitude of its Fourier
amplitude with an empty-domain reference.
"""

import matplotlib.pyplot as plt
from TypedUnit import ureg
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid

um = ureg.micrometer
grid = Grid(resolution=0.1 * um, size_x=18 * um, size_y=12 * um)
experiment = Experiment(grid=grid)
experiment.add_line_pulse(
    position_0=(3 * um, 2 * um),
    position_1=(3 * um, 10 * um),
    duration=2 * ureg.femtosecond,
    delay=8 * ureg.femtosecond,
    amplitude=1,
)
detector = experiment.add_point_detector(position=(14 * um, 6 * um))
experiment.add_cpml(thickness=12)
settings = dict(duration=120 * ureg.femtosecond, store_fields=False, detector_every=2)
reference = experiment.run(**settings).trace(detector)
experiment.add_circle(position=(9 * um, 6 * um), radius=1.5 * um, epsilon_r=2.25)
sample = experiment.run(**settings).trace(detector)

# %%
# The same time window gives identical frequency bins. Use a boxcar window
# so a delay alone does not change the weight given to the peak.
figure, (signal, frequency) = plt.subplots(1, 2, figsize=(9, 3.5), layout="constrained")
for trace, label, style in [(reference, "Vacuum", "--"), (sample, "Circle", "-")]:
    spectrum = trace.spectrum(window="boxcar")
    signal.plot(trace.time.to("fs").magnitude, trace.ez, style, label=label)
    frequency.plot(spectrum.frequency / 1e12, abs(spectrum.amplitude), style)
signal.set(xlabel="Time (fs)", ylabel="Signed field (solver units)", xlim=(30, 95))
signal.legend()
frequency.set(
    xlabel="Frequency (THz)", ylabel="Field amplitude (solver units)", xlim=(0, 250)
)
plt.show()

# %%
# A stronger signal at this cell can arise from focusing. Use line monitors
# in :doc:`reference_flux` to integrate power across an aperture.
