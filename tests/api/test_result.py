"""Result lifetime and compatibility across repeated simulation runs."""

import numpy as np
import matplotlib.pyplot as plt
import pytest
from TypedUnit import ureg
from LightWave2D.result import SimulationResult


def test_results_survive_repeated_runs(experiment):
    experiment.add_point_pulse(
        position=("center", "center"),
        amplitude=1.0,
        duration=2 * ureg.femtosecond,
    )
    detector = experiment.add_point_detector(position=("center", "center"))
    first = experiment.run(store_every=2)
    assert isinstance(first, SimulationResult)
    assert first is experiment.result
    assert first.Ez_t is experiment.Ez_t
    np.testing.assert_array_equal(first.detector_data[:, 0], detector.data)
    fields = first.Ez_t.copy()
    signals = first.detector_data.copy()
    experiment.sources.clear()
    second = experiment.run(store_fields=False)
    assert second.Ez_t is None
    assert not second.detector_data.any()
    np.testing.assert_array_equal(first.Ez_t, fields)
    np.testing.assert_array_equal(first.detector_data, signals)
    assert not np.shares_memory(first.detector_data, second.detector_data)
    figure = first.plot_frame(0)
    plt.close(figure)
    with pytest.raises(RuntimeError, match="No field history"):
        second.plot_frame(0)


def test_animation_uses_recorded_timestamps(experiment):
    result = experiment.run(store_every=3)
    animation = result.render_propagation(skip_frame=1, show=False)
    artists = animation._func(2)
    assert artists[-1].get_text() == f"time: {result.recorded_time_stamp[2]:.1e}"
    assert result.recorded_time_stamp[2] == experiment.grid.time_stamp[6]
    plt.close(animation._fig)


def test_repeated_run_refreshes_material_coefficients(experiment):
    experiment.add_point_pulse(
        position=("center", "center"),
        amplitude=1.0,
        duration=2 * ureg.femtosecond,
    )
    first = experiment.run()
    repeated = experiment.run()
    np.testing.assert_array_equal(first.Ez_t, repeated.Ez_t)
    experiment.add_circle(
        position=("center", "center"), epsilon_r=4.0, radius=2 * ureg.micrometer
    )
    changed = experiment.run()
    assert not np.allclose(first.Ez_t, changed.Ez_t)


def test_material_inspection_preserves_pml_across_geometry_changes(experiment):
    pml = experiment.add_pml()
    baseline = [pml.sigma_x.copy(), pml.sigma_y.copy()]
    circle = experiment.add_circle(
        position=("left", "center"), radius=experiment.grid.dx, epsilon_r=2
    )
    experiment.run(store_fields=False)
    assembled = experiment.get_sigma()
    assert np.any(assembled[0] != baseline[0])
    experiment.components.remove(circle)
    experiment.run(store_fields=False)
    for actual, original, profile in zip(
        experiment.get_sigma(), baseline, (pml.sigma_x, pml.sigma_y)
    ):
        np.testing.assert_array_equal(actual.magnitude, original.magnitude)
        np.testing.assert_array_equal(profile.magnitude, original.magnitude)


def test_measurement_handles_belong_to_run(experiment):
    probe = experiment.add_point_detector(position=("center", "center"))
    experiment.add_point_pulse(
        position=("center", "center"), amplitude=-1, duration=experiment.grid.dt
    )
    upstream = experiment.add_flux_monitor(
        position_0=("30%", "25%"), position_1=("30%", "75%")
    )
    downstream = experiment.add_flux_monitor(
        position_0=("70%", "25%"), position_1=("70%", "75%")
    )
    result = experiment.run(store_fields=False)
    expected = result.detector_spectrum(0)
    for spectrum in (result.trace(probe).spectrum(), result.detector_spectrum(probe)):
        np.testing.assert_array_equal(spectrum.amplitude, expected.amplitude)
        np.testing.assert_array_equal(spectrum.frequency, expected.frequency)
    assert result.flux_record(upstream) is result.flux[0]
    assert result.flux_record(downstream) is result.flux[1]
    with pytest.raises(ValueError, match="not recorded"):
        result.flux_record(object())


def test_field_plot_quantity_and_nearest_time(experiment):
    experiment.add_point_pulse(
        position=("center", "center"), amplitude=-1, duration=experiment.grid.dt
    )
    result = experiment.run(field_every=3)
    figure = experiment.plot_frame(time=experiment.grid.dt * 3.4, quantity="abs_ez")
    axes = figure.axes[0]
    np.testing.assert_array_equal(
        axes.collections[0].get_array(), abs(result.Ez_t[1].T)
    )
    assert axes.collections[0].get_clim()[0] == 0
    assert axes.get_title() == f"time: {result.recorded_time_stamp[1]:.6g}"
    assert "µm" in axes.get_xlabel()
    assert axes.xaxis.get_major_formatter()(1e-6) == "1"
    plt.close(figure)
    legacy = result.plot_frame(1, show_intensity=True)
    np.testing.assert_array_equal(
        legacy.axes[0].collections[0].get_array(), abs(result.Ez_t[1].T)
    )
    plt.close(legacy)
    with pytest.raises(ValueError, match="exactly one"):
        result.plot_frame(0, time=experiment.grid.dt)
    with pytest.raises(ValueError, match="quantity"):
        result.plot_frame(0, quantity="power")
    movie = result.render_propagation(
        show=False, quantity="abs_ez", auto_adjust_clim=True
    )
    artist = movie._func(1)[0]
    np.testing.assert_array_equal(artist.get_array(), abs(result.Ez_t[1].T))
    assert artist.get_clim()[0] == 0
    plt.close(movie._fig)
