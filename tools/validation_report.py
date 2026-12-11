"""Generate the numerical results included in the release documentation."""

from pathlib import Path
import runpy
import numpy as np


def validation_table():
    """Run normalized planar benchmarks against the loaded native solver.

    Returns
    -------
    str
        reStructuredText table of dimensionless observables and targets.
    """
    fixture = runpy.run_path(
        str(
            Path(__file__).resolve().parents[1]
            / "tests/physics/test_physics_accuracy.py"
        )
    )
    plane = fixture["plane"]
    times, baseline = plane()
    _, sample = plane(dielectric=True)
    arrivals = times[np.argmax(baseline[:, :2], axis=0)]
    speed = 10 / (arrivals[1] - arrivals[0])
    incident = baseline[times < 80, 1].max()
    reflected = (sample - baseline)[(times > 95) & (times < 130), 1].min() / incident
    transmitted = sample[(times > 130) & (times < 160), 2].max() / incident
    errors = []
    for timestamps, fields in ((times, baseline), plane(0.5)):
        window = (timestamps > 95) & (timestamps < 133)
        exact = np.exp(-(((timestamps[window] - 114) / 6) ** 2))
        errors.append(np.sqrt(np.mean((fields[window, 2] - exact) ** 2)))
    rows = [
        ("Vacuum speed", speed, 1, 0.02),
        ("Reflected field", reflected, -1 / 3, 0.025),
        ("Transmitted field", transmitted, 2 / 3, 0.04),
        ("Pulse RMS error at unit spacing", errors[0], 0, 0.02),
        ("Fine to coarse RMS error ratio", errors[1] / errors[0], 0, 0.5),
    ]
    for axis, direction in enumerate("xy"):
        for thickness in (20, 49):
            ratio = fixture["boundary_return"](axis=axis, thickness=thickness)
            rows.append(
                (f"CPML return along {direction} ({thickness} cells)", ratio, 0, 1e-3)
            )
    lines = [
        ".. list-table::",
        "   :header-rows: 1",
        "",
        "   * - Observable\n     - Measured\n     - Target\n     - Absolute tolerance",
    ]
    for name, value, target, tolerance in rows:
        if not abs(value - target) < tolerance:
            raise ValueError(
                f"{name} outside tolerance ({value} versus {target} ± {tolerance})"
            )
        lines.append(
            f"   * - {name}\n     - {value:.6g}\n     - {target:.6g}\n     - {tolerance:g}"
        )
    return "\n".join(lines)


if __name__ == "__main__":
    print(validation_table())
