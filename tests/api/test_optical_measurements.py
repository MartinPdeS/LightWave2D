"""Run-local duration, dielectric materials and streamed spectral maps."""

import matplotlib.pyplot as plt
import numpy as np
import pytest
from TypedUnit import ureg
from LightWave2D import Material


def test_duration_preserves_grid_and_resolves_physical_endpoint(experiment):
    grid = experiment.grid
    detector = experiment.add_point_detector(position=("center", "center"))
    for duration, steps in [(4 * grid.dt, 5), (4.3 * grid.dt, 6), (35 * grid.dt, 36)]:
        result = experiment.run(duration=duration.to("femtosecond"), field_every=2)
        trace = result.trace(detector)
        assert trace.ez.shape == (steps,)
        assert result.Ez_t.shape == ((steps + 1) // 2, *grid.shape)
        np.testing.assert_allclose(
            trace.time.to("second").magnitude,
            np.arange(steps) * grid.dt.to("second").magnitude,
            atol=0,
        )
    assert experiment.run().Ez_t.shape[0] == grid.n_steps == 20
    for duration in (0 * grid.dt, -grid.dt, np.nan * grid.dt):
        with pytest.raises(ValueError):
            experiment.run(duration=duration)
    with pytest.raises(TypeError):
        experiment.run(duration=10)


def test_material_matches_relative_permittivity(experiment):
    glass = Material(refractive_index=1.5)
    geometry = dict(position=("center", "center"), radius=experiment.grid.dx)
    circle = experiment.add_circle(material=glass, **geometry)
    mesh = experiment.get_epsilon().copy()
    experiment.components.remove(circle)
    experiment.add_circle(epsilon_r=2.25, **geometry)
    np.testing.assert_array_equal(mesh.magnitude, experiment.get_epsilon().magnitude)
    with pytest.raises(ValueError):
        experiment.add_circle(material=glass, epsilon_r=2, **geometry)
    with pytest.raises(ValueError):
        Material(refractive_index=-1)


def test_streamed_maps_match_complex_projection_without_field_history(experiment):
    grid = experiment.grid
    wavelengths = np.array([5.17, 8.11]) * ureg.micrometer
    monitor = experiment.add_field_monitor(
        wavelengths=wavelengths, position_0=("80%", "top"), position_1=("20%", "bottom")
    )
    experiment.add_point_pulse(
        position=("40%", "center"), duration=grid.dt * 2, amplitude=1
    )
    full = experiment.run()
    sparse = experiment.run(store_fields=False, detector_every=3, field_every=2)
    record = sparse.field_map(monitor)
    phase = (
        -2j
        * np.pi
        * (299792458 / wavelengths.to("meter").magnitude[:, None])
        * grid.time_stamp.to("second").magnitude
    )
    expected = np.einsum("kt,txy->kxy", np.exp(phase), full.Ez_t[:, 1:8, :]) * (
        2 / grid.n_steps
    )
    np.testing.assert_allclose(record.ez, expected, atol=1e-14)
    assert sparse.Ez_t is None and np.any(abs(record.ez.imag) > 0.01)
    np.testing.assert_array_equal(record.x.magnitude, grid.x_stamp[1:8].magnitude)
    np.testing.assert_array_equal(record.y.magnitude, grid.y_stamp.magnitude)
    assert not np.shares_memory(record.ez, full.field_map(monitor).ez)
    for quantity in ("amplitude", "phase"):
        axes = record.plot(wavelength=wavelengths[0], quantity=quantity)
        plt.close(axes.figure)
    with pytest.raises(ValueError):
        experiment.add_field_monitor(wavelengths=0.1 * ureg.micrometer)
