"""Public CPML and broadband measurements with independently known powers."""

import numpy as np
import pytest
from TypedUnit import ureg
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid


def test_flux_box_and_broadband():
    """Check all four outward signs and the two independent reference powers."""
    experiment = Experiment(
        grid=Grid(
            resolution=0.1 * ureg.micrometer,
            size_x=8 * ureg.micrometer,
            size_y=6 * ureg.micrometer,
            n_steps=128,
        )
    )
    experiment.add_cpml(thickness=8)
    experiment.add_point_pulse(
        position=("15%", "50%"), amplitude=1.0, duration=1 * ureg.femtosecond
    )
    upstream = experiment.add_flux_monitor(
        position_0=("25%", "25%"), position_1=("25%", "75%")
    )
    downstream = experiment.add_flux_monitor(
        position_0=("75%", "25%"), position_1=("75%", "75%")
    )
    box = experiment.add_flux_box(lower=("35%", "30%"), upper=("65%", "70%"))
    reference = experiment.run(store_fields=False)
    sample = experiment.run(store_fields=False)
    settings = dict(upstream=upstream, downstream=downstream, reference=reference)
    empty = sample.broadband(**settings, box=box)
    band = np.isfinite(empty.transmission) & np.isfinite(empty.reflection)
    assert np.count_nonzero(band) > 1
    np.testing.assert_array_equal(empty.scattering[band], 0)
    np.testing.assert_array_equal(empty.reflection[band], 0)
    np.testing.assert_array_equal(empty.transmission[band], 1)
    assert sample.broadband(**settings).scattering is None

    # A single Fourier bin with unit impedance. The scattered wave carries
    # one quarter of the incident power per unit length on every edge.
    wave = np.cos(2 * np.pi * 8 * np.arange(128) / 128)[:, None]
    for monitor in (upstream, downstream, *box):
        incident = reference.flux_record(monitor).data
        total = sample.flux_record(monitor).data
        incident[:] = wave[:, :, None]
        if monitor is upstream:
            total[:, :, 0] = 0.8 * wave
            total[:, :, 1] = 1.2 * wave
        elif monitor is downstream:
            incident[:] *= 2
            total[:] = wave[:, :, None]
        else:
            total[:, :, 0] = 1.5 * wave
            total[:, :, 1] = (1 + 0.5 * monitor.normal) * wave
    spectrum = sample.broadband(**settings, box=box)
    perimeter = sum((len(edge.indexes) - 1) * edge.spacing for edge in box)
    aperture = (len(upstream.indexes) - 1) * upstream.spacing
    assert spectrum.scattering[8] == pytest.approx(0.25 * perimeter / aperture)
    assert spectrum.reflection[8] == pytest.approx(0.04)
    assert spectrum.transmission[8] == pytest.approx(0.25)
    assert np.isnan(spectrum.scattering[1])
    with pytest.raises(ValueError, match="outward"):
        sample.broadband(**settings, box=box[:3])
    with pytest.raises(ValueError, match="toward"):
        sample.broadband(reference=reference, upstream=downstream, downstream=upstream)
    with pytest.raises(ValueError, match="sampling"):
        experiment.run(store_fields=False, detector_every=2).broadband(**settings)


def test_invalid_box_preserves_monitors(experiment):
    """Reject inverted corners without leaving partial monitors."""
    with pytest.raises(ValueError):
        experiment.add_flux_box(lower=("70%", "25%"), upper=("30%", "75%"))
    assert not experiment.flux_monitors


def test_boundary_selection(experiment):
    """Validate thickness and replace the old layer only on success."""
    previous = experiment.add_pml()
    for thickness in (True, 1.1, 0, -1, 2):
        with pytest.raises(ValueError, match="thickness"):
            experiment.add_cpml(thickness=thickness)
    assert experiment.pml is previous
    experiment.add_cpml(thickness=1)
    assert experiment.pml is None
    experiment.add_pml()
    assert experiment.cpml_thickness == 0


def test_cpml_suppresses_left_wall_echo():
    """Check SI scaling and the low-coordinate strip through Experiment.run."""
    micrometer = ureg.micrometer
    grid = Grid(
        resolution=0.1 * micrometer,
        size_x=26 * micrometer,
        size_y=48 * micrometer,
        n_steps=250,
    )
    experiment = Experiment(grid=grid)
    experiment.add_line_pulse(
        position_0=(8 * micrometer, "10%"),
        position_1=(8 * micrometer, "90%"),
        amplitude=1.0,
        duration=2 * ureg.femtosecond,
        delay=8 * ureg.femtosecond,
    )
    detector = experiment.add_point_detector(position=(6 * micrometer, "center"))
    bare = experiment.run(store_fields=False).trace(detector)
    experiment.add_cpml(thickness=20)
    absorbed = experiment.run(store_fields=False).trace(detector)
    # Direct arrival near 15 fs, earliest layer echo near 41 fs, wall near 55 fs.
    late = bare.time.to("femtosecond").magnitude > 32
    wall = np.max(np.abs(bare.ez[late]))
    assert wall > 0.5
    assert np.max(np.abs(absorbed.ez[late])) < 1e-3 * wall
    np.testing.assert_allclose(absorbed.ez[~late], bare.ez[~late], atol=1e-7)
