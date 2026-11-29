"""Nondispersive optical materials for component factories."""

from dataclasses import dataclass
import numpy as np
from TypedUnit import ureg


@dataclass(frozen=True, kw_only=True)
class Material:
    """A lossless, nonmagnetic dielectric shared by any number of components.

    Parameters
    ----------
    refractive_index : float
        Positive, real, dimensionless index at the wavelengths of interest.
    """

    refractive_index: float

    def __post_init__(self):
        index = self.refractive_index
        if hasattr(index, "to"):
            index = index.to("").magnitude
        if (
            np.ndim(index)
            or np.iscomplexobj(index)
            or not np.isfinite(index)
            or index <= 0
        ):
            raise ValueError("refractive_index must be a finite positive real scalar.")
        object.__setattr__(self, "refractive_index", float(index))

    @property
    def epsilon_r(self):
        """Relative permittivity (dimensionless)."""
        return self.refractive_index**2


def component_properties(*, material, epsilon_r, sigma):
    """Resolve a material or explicit material properties for a native shape."""
    if material is not None:
        if not isinstance(material, Material):
            raise TypeError("material must be a Material.")
        if epsilon_r is not None or sigma is not None:
            raise ValueError("Supply material or explicit epsilon_r and sigma.")
        epsilon_r = material.epsilon_r
    if epsilon_r is None:
        raise TypeError("Supply material or epsilon_r.")
    if sigma is None:
        sigma = 0 * ureg.siemens / ureg.meter
    return epsilon_r, sigma
