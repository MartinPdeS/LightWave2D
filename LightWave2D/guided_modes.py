"""Axis-aligned scalar Ez eigenmodes and directional Yee-grid launch currents."""

from dataclasses import dataclass
import numpy as np
from TypedUnit import ureg
from LightWave2D.physics import Physics
from LightWave2D.binary import interface_simulator


@dataclass(frozen=True, kw_only=True)
class GuidedMode:
    """Solved incident mode on one run's source cross-section.

    Attributes
    ----------
    coordinate : length quantity
        Transverse sample positions, in increasing order.
    ez : quantity
        Real peak electric profile in V/m, including zero-valued endpoints.
    effective_index : float
        Discrete propagation wavenumber divided by the vacuum wavenumber.
    """

    coordinate: object
    ez: object
    effective_index: float


@dataclass(frozen=True, eq=False, kw_only=True)
class GuidedModeSource:
    """Configuration of a monochromatic directional source on an interior line."""

    grid: object
    position_0: tuple
    position_1: tuple
    wavelength: object
    mode_index: int
    direction: int
    power: object

    def __post_init__(self):
        if (
            isinstance(self.mode_index, bool)
            or not isinstance(self.mode_index, (int, np.integer))
            or self.mode_index < 0
        ):
            raise ValueError("mode_index must be a nonnegative integer.")
        if isinstance(self.direction, bool) or self.direction not in (-1, 1):
            raise ValueError("direction must be -1 or +1.")
        for quantity, unit in ((self.wavelength, "meter"), (self.power, "watt/meter")):
            if not hasattr(quantity, "to"):
                raise TypeError(f"Expected a physical quantity compatible with {unit}.")
            value = quantity.to(unit).magnitude
            if np.ndim(value) or not np.isfinite(value) or value <= 0:
                raise ValueError(f"Expected a finite positive scalar in {unit}.")

    def add_to_ax(self, ax):
        """Draw the configured cross-section on axes with meter coordinates."""
        ends = [
            self.grid.get_coordinate(x=x, y=y)
            for x, y in (self.position_0, self.position_1)
        ]
        return ax.plot(
            [p.x.to("meter").magnitude for p in ends],
            [p.y.to("meter").magnitude for p in ends],
            label="guided-mode source",
        )[0]

    def prepare(self, *, epsilon, sigma_x, sigma_y):
        """Solve the lossless transverse Yee eigenproblem for the current geometry."""
        from scipy.linalg import eigh_tridiagonal

        grid = self.grid
        first, last = [
            grid.get_coordinate(x=x, y=y) for x, y in (self.position_0, self.position_1)
        ]
        vertical = first.x_index == last.x_index
        if vertical == (first.y_index == last.y_index):
            raise ValueError(
                "A guided-mode cross-section must be a nonzero axis-aligned line."
            )
        plane = first.x_index if vertical else first.y_index
        start, stop = sorted(
            (first.y_index, last.y_index) if vertical else (first.x_index, last.x_index)
        )
        normal_size = grid.n_x if vertical else grid.n_y
        if not 1 <= plane < normal_size - 1 or stop - start < 3:
            raise ValueError(
                "Use an interior launch plane with at least four transverse samples."
            )
        transverse = slice(start, stop + 1)
        oriented = epsilon if vertical else epsilon.T
        section = oriented[plane, transverse]
        if not np.all(oriented[plane - 1 : plane + 2, transverse] == section):
            raise ValueError(
                "The guide must be longitudinally uniform around the launch plane."
            )
        for conductivity in (sigma_x, sigma_y):
            mesh = conductivity if vertical else conductivity.T
            if np.any(mesh[plane - 1 : plane + 2, transverse].magnitude != 0):
                raise ValueError(
                    "Place the source cross-section in lossless material outside the PML."
                )

        spacing = (grid.dy if vertical else grid.dx).to("meter").magnitude
        normal_spacing = (grid.dx if vertical else grid.dy).to("meter").magnitude
        dt = grid.dt.to("second").magnitude
        mu = Physics.mu_0.to("henry/meter").magnitude
        omega = 2 * np.pi * 299792458.0 / self.wavelength.to("meter").magnitude
        if omega * dt >= np.pi:
            raise ValueError(
                "Guided-mode frequency must be below the solver Nyquist frequency."
            )
        discrete_omega = 2 * np.sin(omega * dt / 2) / dt
        potential = mu * section.to("farad/meter").magnitude * discrete_omega**2
        # Ez vanishes at the two aperture endpoints. The descending eigenvalue
        # order puts the nodeless fundamental first.
        diagonal = potential[1:-1] - 2 / spacing**2
        selected = len(diagonal) - 1 - self.mode_index
        if selected < 0:
            raise ValueError("mode_index exceeds the size of the cross-section.")
        eigenvalues, vectors = eigh_tridiagonal(
            diagonal,
            np.full(len(diagonal) - 1, 1 / spacing**2),
            select="i",
            select_range=(selected, selected),
        )
        if eigenvalues[0] <= max(potential[0], potential[-1]):
            raise ValueError(
                "No bound mode at this index. Include core and cladding in the cross-section."
            )
        transverse_eigenvalue = np.sqrt(eigenvalues[0])
        half_phase_sine = normal_spacing * transverse_eigenvalue / 2
        if half_phase_sine >= 1:
            raise ValueError(
                "The guided mode is unresolved along propagation. Refine the grid."
            )
        half_phase = np.arcsin(half_phase_sine)
        admittance = transverse_eigenvalue / (mu * discrete_omega)
        profile = np.pad(vectors[:, 0], 1)
        profile *= np.sign(profile[np.argmax(abs(profile))])
        # FluxRecord centers H in space and E in time. Include those cosine
        # factors so a traveling eigenmode yields the specified measured W/m.
        flux = (
            0.5
            * admittance
            * np.cos(half_phase)
            * np.cos(omega * dt / 2)
            * np.sum(profile**2)
            * spacing
        )
        profile *= np.sqrt(self.power.to("watt/meter").magnitude / flux)
        coordinate = (grid.y_stamp if vertical else grid.x_stamp)[transverse].copy()
        mode = GuidedMode(
            coordinate=coordinate,
            ez=profile * ureg.volt / ureg.meter,
            effective_index=(2 * half_phase / normal_spacing) / (omega / 299792458.0),
        )
        electric = (
            dt
            * admittance
            * profile
            / (section.to("farad/meter").magnitude * normal_spacing)
        )
        magnetic = (
            (-1 if vertical else 1)
            * self.direction
            * dt
            * profile
            / (mu * normal_spacing)
        )
        launch = interface_simulator._ModeLaunch(
            0 if vertical else 1,
            self.direction,
            plane,
            start,
            omega,
            half_phase,
            electric,
            magnetic,
        )
        return mode, launch
