"""Spatially resolved Fourier amplitudes for selected vacuum wavelengths."""

from dataclasses import dataclass
import matplotlib.pyplot as plt
import numpy as np
from TypedUnit import ureg
from matplotlib.patches import Rectangle
from LightWave2D.binary import interface_simulator


@dataclass(frozen=True, eq=False, kw_only=True)
class FieldMonitor:
    """Rectangular grid region with inclusive corners and vacuum wavelengths."""

    x_slice: slice
    y_slice: slice
    wavelengths: object
    grid: object

    def add_to_ax(self, ax):
        """Outline the sampled rectangle in meter coordinates on a setup plot."""
        x = self.grid.x_stamp[self.x_slice].to("meter").magnitude
        y = self.grid.y_stamp[self.y_slice].to("meter").magnitude
        rectangle = Rectangle(
            (x[0], y[0]),
            x[-1] - x[0],
            y[-1] - y[0],
            fill=False,
            linestyle="--",
            edgecolor="purple",
            label="field monitor",
        )
        return ax.add_patch(rectangle)

    def prepare(self):
        """Allocate an independent complex map and native accumulator for one run."""
        x = self.grid.x_stamp[self.x_slice].copy()
        y = self.grid.y_stamp[self.y_slice].copy()
        omega = 2 * np.pi * 299792458.0 / self.wavelengths.to("meter").magnitude
        amplitude = np.zeros((len(omega), len(x), len(y)), dtype=np.complex128)
        record = FieldMap(wavelengths=self.wavelengths.copy(), x=x, y=y, ez=amplitude)
        return record, interface_simulator._FieldMap(
            self.x_slice.start, self.y_slice.start, omega, amplitude
        )


@dataclass(frozen=True, kw_only=True)
class FieldMap:
    """Peak-amplitude phasors with axes (wavelength, x, y) in solver units.

    The rectangular-window transform uses 2/N times the sum of Ez(t)
    multiplied by exp(-i omega t). Coordinates and vacuum wavelengths carry units.
    """

    wavelengths: object
    x: object
    y: object
    ez: np.ndarray

    def plot(self, *, wavelength, quantity="amplitude", ax=None):
        """Plot a recorded wavelength plane.

        Parameters
        ----------
        wavelength : length quantity
            One of the configured vacuum wavelengths.
        quantity : {"amplitude", "phase"}
            Peak field magnitude or phase angle in radians.
        ax : matplotlib.axes.Axes, optional
            Destination axes.

        Returns
        -------
        matplotlib.axes.Axes
            Axes containing the field map and its physical coordinates.
        """
        value = wavelength.to("meter").magnitude
        if np.ndim(value):
            raise ValueError("Select one scalar wavelength.")
        recorded = self.wavelengths.to("meter").magnitude
        index = int(np.argmin(abs(recorded - value)))
        if not np.isclose(recorded[index], value, atol=0, rtol=1e-12):
            raise ValueError("Select one of the recorded wavelengths.")
        field = self.ez[index]
        if quantity == "amplitude":
            data, options, label = abs(field), {"vmin": 0}, "|Ez| (solver units)"
        elif quantity == "phase":
            data, options, label = (
                np.angle(field),
                {"cmap": "twilight", "vmin": -np.pi, "vmax": np.pi},
                "Phase (rad)",
            )
        else:
            raise ValueError("quantity must be 'amplitude' or 'phase'.")
        if ax is None:
            _, ax = plt.subplots()
        image = ax.pcolormesh(
            self.x.to("micrometer").magnitude,
            self.y.to("micrometer").magnitude,
            data.T,
            shading="auto",
            **options,
        )
        ax.set(
            xlabel="x (µm)", ylabel="y (µm)", title=f"{wavelength:~P}", aspect="equal"
        )
        ax.figure.colorbar(image, ax=ax, label=label)
        return ax


def field_monitor(*, grid, position_0, position_1, wavelengths):
    """Resolve inclusive region bounds and validate the requested optical band."""
    first = grid.get_coordinate(x=position_0[0], y=position_0[1])
    last = grid.get_coordinate(x=position_1[0], y=position_1[1])
    if not hasattr(wavelengths, "to"):
        raise TypeError("wavelengths must be a length quantity or quantity array.")
    values = np.atleast_1d(wavelengths.to("meter").magnitude)
    if (
        values.ndim != 1
        or not values.size
        or not np.all(np.isfinite(values))
        or np.any(values <= 0)
    ):
        raise ValueError("wavelengths must contain finite positive lengths.")
    if np.unique(values).size != values.size:
        raise ValueError("wavelengths must be distinct.")
    if np.any(299792458.0 / values >= 0.5 / grid.dt.to("second").magnitude):
        raise ValueError(
            "Field-map frequencies must be below the solver Nyquist frequency."
        )
    return FieldMonitor(
        grid=grid,
        x_slice=slice(
            min(first.x_index, last.x_index), max(first.x_index, last.x_index) + 1
        ),
        y_slice=slice(
            min(first.y_index, last.y_index), max(first.y_index, last.y_index) + 1
        ),
        wavelengths=values.copy() * ureg.meter,
    )
