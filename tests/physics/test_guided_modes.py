"""Independent slab dispersion, power and direction checks for guided launches."""

import numpy as np
import pytest
from scipy.optimize import brentq
from TypedUnit import ureg
from LightWave2D import Material
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid


def test_symmetric_slab_dispersion_converges():
    """Compare the fundamental to the continuum even-TE slab dispersion relation."""
    index = 1.6
    thickness = 1 * ureg.micrometer
    wavelength = 1.55 * ureg.micrometer
    half_width_k0 = (np.pi * thickness / wavelength).to("").magnitude
    normalized_frequency = half_width_k0 * np.sqrt(index**2 - 1)
    root = brentq(
        lambda u: u * np.tan(u) - np.sqrt(normalized_frequency**2 - u**2),
        0,
        np.pi / 2 - 1e-8,
    )
    expected = np.sqrt(index**2 - (root / half_width_k0) ** 2)
    errors = []
    for spacing in (0.1, 0.05, 0.025):
        grid = Grid(
            resolution=spacing * ureg.micrometer,
            size_x=6 * ureg.micrometer,
            size_y=8 * ureg.micrometer,
        )
        experiment = Experiment(grid=grid)
        experiment.add_waveguide(
            material=Material(refractive_index=index),
            width=thickness,
            position_0=("left", "center"),
            position_1=("right", "center"),
        )
        source = experiment.add_guided_mode_source(
            position_0=("center", "bottom"),
            position_1=("center", "top"),
            wavelength=wavelength,
        )
        result = experiment.run(duration=grid.dt, store_fields=False)
        errors.append(abs(result.guided_mode(source).effective_index - expected))
    assert errors[-1] < 0.002
    assert errors[1] < errors[0] / 3 and errors[2] < errors[1] / 3


@pytest.mark.parametrize(
    "vertical,direction,mode_index", [(True, 1, 0), (False, -1, 1)]
)
def test_launched_mode_power_and_direction(*, vertical, direction, mode_index):
    """Measure E times H on both sides after arrival and before boundary returns."""

    def position(normal, transverse):
        return (normal, transverse) if vertical else (transverse, normal)

    size_x, size_y = position(24, 6)
    grid = Grid(
        resolution=0.05 * ureg.micrometer,
        size_x=size_x * ureg.micrometer,
        size_y=size_y * ureg.micrometer,
        n_steps=400,
    )
    experiment = Experiment(grid=grid)
    experiment.add_waveguide(
        material=Material(refractive_index=1.6),
        width=ureg.micrometer * 1,
        position_0=position("0%", "center"),
        position_1=position("100%", "center"),
    )
    period = 40 * grid.dt
    source = experiment.add_guided_mode_source(
        position_0=position("50%", "5%"),
        position_1=position("50%", "95%"),
        wavelength=period * 299792458 * ureg.meter / ureg.second,
        direction=direction,
        mode_index=mode_index,
        power=2 * ureg.watt / ureg.meter,
    )
    monitors = [
        experiment.add_flux_monitor(
            position_0=position(where, "5%"),
            position_1=position(where, "95%"),
            normal=direction,
        )
        for where in ("48%", "52%")
    ]
    result = experiment.run(store_fields=False)
    profile = result.guided_mode(source).ez.magnitude[1:-1]
    assert np.count_nonzero(np.diff(np.signbit(profile))) == mode_index
    powers = []
    for monitor in monitors:
        flux = result.flux_record(monitor)
        electric, magnetic = flux.data[200:400].transpose(2, 0, 1)
        powers.append(
            direction
            * np.trapezoid(np.mean(electric * magnetic, axis=0), dx=flux.spacing)
        )
    forward, backward = powers[::-1] if direction == 1 else powers
    assert forward == pytest.approx(2, rel=0.01)
    assert abs(backward) < 0.005


def test_uniform_cross_section_has_no_bound_mode(experiment):
    experiment.add_guided_mode_source(
        position_0=("center", "bottom"),
        position_1=("center", "top"),
        wavelength=6 * ureg.micrometer,
    )
    with pytest.raises(ValueError, match="No bound mode"):
        experiment.run()
