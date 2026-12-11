#!/usr/bin/env python
# -*- coding: utf-8 -*-


from functools import wraps
from typing import Tuple
import logging
import numpy
from pydantic.dataclasses import dataclass
from TypedUnit import ureg
from LightWave2D.field_maps import field_monitor, FieldMonitor
from LightWave2D.guided_modes import GuidedModeSource
from LightWave2D.materials import component_properties
from LightWave2D.monitors import FluxMonitor
from LightWave2D.result import SimulationResult
from LightWave2D.physics import Physics
from LightWave2D.grid import Grid
from LightWave2D import visualization
from LightWave2D import components
from LightWave2D import source
from LightWave2D.detector import PointDetector
from LightWave2D.pml import PML
from LightWave2D.binary import interface_simulator
from LightWave2D.utils import config_dict


LOGGER = logging.getLogger(__name__)


@dataclass(config=config_dict, kw_only=True)
class Experiment(interface_simulator.FDTDSimulator):
    """Class representing an FDTD simulation experiment."""

    grid: Grid
    """The grid of the simulation mesh."""

    def __post_init__(self):
        self.sources = []
        self.components = []
        self.detectors = []
        self.field_monitors = []
        self.flux_monitors = []
        self.result = None
        self.Ez_t = None
        self.recorded_time_stamp = None
        self.epsilon = numpy.ones(self.grid.shape) * Physics.epsilon_0
        self.pml = None
        self.cpml_thickness = 0

        super().__init__()

    def get_gradient(self, field: numpy.ndarray, axis: str) -> numpy.ndarray:
        """
        Compute the gradient of the field along the specified axis.

        Parameters
        ----------
        field : numpy.ndarray)
            The field to compute the gradient for.
        axis : str
            The axis along which to compute the gradient ('x' or 'y').

        Returns
        -------
        numpy.ndarray
            The computed gradient.
        """
        if axis == "x":
            gradient = numpy.diff(field, axis=0) / self.grid.dx
        elif axis == "y":
            gradient = numpy.diff(field, axis=1) / self.grid.dy
        else:
            raise ValueError("Axis must be 'x' or 'y'.")
        return gradient

    def plot(self, *args, **kwargs):
        """Plot the simulation setup; see visualization.plot."""
        from LightWave2D.visualization import plot

        return plot(self, *args, **kwargs)

    def add_to_component(function):
        @wraps(function)
        def wrapper(self, **kwargs):
            component = function(self, **kwargs)
            self.components.append(component)
            return component

        return wrapper

    def add_to_source(function):
        @wraps(function)
        def wrapper(self, **kwargs):
            source = function(self, **kwargs)
            self.sources.append(source)
            return source

        return wrapper

    def add_to_detector(function):
        @wraps(function)
        def wrapper(self, **kwargs):
            detector = function(self, **kwargs)
            self.detectors.append(detector)
            return detector

        return wrapper

    def add_cpml(self, *, thickness: int = 20) -> None:
        """Replace the boundary treatment with convolutional PML on all sides.

        Parameters
        ----------
        thickness : int
            Cells per edge. Leave at least three interior cells and keep
            sources and measurements outside the absorbing strips.
        """
        if (
            isinstance(thickness, bool)
            or not isinstance(thickness, (int, numpy.integer))
            or not 1 <= thickness <= (min(self.grid.shape) - 3) // 2
        ):
            raise ValueError(
                "CPML thickness must be a positive cell count leaving three interior cells."
            )
        self.cpml_thickness = int(thickness)
        self.pml = None

    def add_pml(
        self,
        *,
        width="10%",
        sigma_max=0.045 * ureg.siemens / ureg.meter,
        order=3,
    ) -> PML:
        """Configure the graded absorbing layer on all four boundaries.

        Parameters
        ----------
        width : str or float
            Percentage of each axis at each edge, strictly between 0 and 50.
        sigma_max : quantity
            Peak conductivity at the boundary, in S/m.
        order : int
            Positive polynomial grading order.

        Returns
        -------
        PML
            Configured object on the experiment grid.
        """
        self.pml = PML(
            grid=self.grid,
            width=width,
            sigma_max=sigma_max,
            order=order,
        )
        self.cpml_thickness = 0
        return self.pml

    @add_to_component
    def add_circle(
        self,
        *,
        position,
        radius,
        material=None,
        epsilon_r=None,
        sigma=None,
        facecolor="lightblue",
        edgecolor="blue",
        alpha=0.3,
        rotation=0.0,
    ) -> components.Circle:
        """Add a dielectric circle.

        Parameters
        ----------
        position : tuple
            Physical (x, y) lengths, axis names, or percentages of the sampled extent.
        radius : quantity
            Distance from the center to the circle boundary. For example, 1 micrometer.
        material : Material, optional
            Reusable lossless dielectric. Alternatively supply epsilon_r and sigma.
        epsilon_r : float, optional
            Relative permittivity inside the component, dimensionless.
        sigma : quantity
            Material conductivity in S/m. Defaults to zero.
        facecolor : color
            Matplotlib fill or marker color.
        edgecolor : color
            Edge color accepted by the native model.
        alpha : float
            Appearance opacity between zero and one.
        rotation : float
            Rotation angle in degrees.

        Returns
        -------
        Circle
            Configured object on the experiment grid.
        """
        epsilon_r, sigma = component_properties(
            material=material, epsilon_r=epsilon_r, sigma=sigma
        )
        return components.Circle(
            grid=self.grid,
            position=position,
            radius=radius,
            epsilon_r=epsilon_r,
            sigma=sigma,
            facecolor=facecolor,
            edgecolor=edgecolor,
            alpha=alpha,
            rotation=rotation,
        )

    @add_to_component
    def add_ellipse(
        self,
        *,
        position,
        width,
        height,
        material=None,
        epsilon_r=None,
        sigma=None,
        facecolor="lightblue",
        edgecolor="blue",
        alpha=0.3,
        rotation=0.0,
    ) -> components.Ellipse:
        """Add a dielectric ellipse.

        Parameters
        ----------
        position : tuple
            Physical (x, y) lengths, axis names, or percentages of the sampled extent.
        width : quantity
            Physical width. For example, 1 micrometer.
        height : quantity
            Full height of the ellipse. For example, 1 micrometer.
        material : Material, optional
            Reusable lossless dielectric. Alternatively supply epsilon_r and sigma.
        epsilon_r : float, optional
            Relative permittivity inside the component, dimensionless.
        sigma : quantity
            Material conductivity in S/m. Defaults to zero.
        facecolor : color
            Matplotlib fill or marker color.
        edgecolor : color
            Edge color accepted by the native model.
        alpha : float
            Appearance opacity between zero and one.
        rotation : float
            Rotation angle in degrees.

        Returns
        -------
        Ellipse
            Configured object on the experiment grid.
        """
        epsilon_r, sigma = component_properties(
            material=material, epsilon_r=epsilon_r, sigma=sigma
        )
        return components.Ellipse(
            grid=self.grid,
            position=position,
            width=width,
            height=height,
            epsilon_r=epsilon_r,
            sigma=sigma,
            facecolor=facecolor,
            edgecolor=edgecolor,
            alpha=alpha,
            rotation=rotation,
        )

    @add_to_component
    def add_square(
        self,
        *,
        position,
        side_length,
        material=None,
        epsilon_r=None,
        sigma=None,
        facecolor="lightblue",
        edgecolor="blue",
        alpha=0.3,
        rotation=0.0,
    ) -> components.Square:
        """Add a dielectric square.

        Parameters
        ----------
        position : tuple
            Physical (x, y) lengths, axis names, or percentages of the sampled extent.
        side_length : quantity
            Length of one side. For example, 1 micrometer.
        material : Material, optional
            Reusable lossless dielectric. Alternatively supply epsilon_r and sigma.
        epsilon_r : float, optional
            Relative permittivity inside the component, dimensionless.
        sigma : quantity
            Material conductivity in S/m. Defaults to zero.
        facecolor : color
            Matplotlib fill or marker color.
        edgecolor : color
            Edge color accepted by the native model.
        alpha : float
            Appearance opacity between zero and one.
        rotation : float
            Rotation angle in degrees.

        Returns
        -------
        Square
            Configured object on the experiment grid.
        """
        epsilon_r, sigma = component_properties(
            material=material, epsilon_r=epsilon_r, sigma=sigma
        )
        return components.Square(
            grid=self.grid,
            position=position,
            side_length=side_length,
            epsilon_r=epsilon_r,
            sigma=sigma,
            facecolor=facecolor,
            edgecolor=edgecolor,
            alpha=alpha,
            rotation=rotation,
        )

    @add_to_component
    def add_triangle(
        self,
        *,
        position,
        side_length,
        material=None,
        epsilon_r=None,
        sigma=None,
        facecolor="lightblue",
        edgecolor="blue",
        alpha=0.3,
        rotation=0.0,
    ) -> components.Triangle:
        """Add a dielectric triangle.

        Parameters
        ----------
        position : tuple
            Physical (x, y) lengths, axis names, or percentages of the sampled extent.
        side_length : quantity
            Length of one side. For example, 1 micrometer.
        material : Material, optional
            Reusable lossless dielectric. Alternatively supply epsilon_r and sigma.
        epsilon_r : float, optional
            Relative permittivity inside the component, dimensionless.
        sigma : quantity
            Material conductivity in S/m. Defaults to zero.
        facecolor : color
            Matplotlib fill or marker color.
        edgecolor : color
            Edge color accepted by the native model.
        alpha : float
            Appearance opacity between zero and one.
        rotation : float
            Rotation angle in degrees.

        Returns
        -------
        Triangle
            Configured object on the experiment grid.
        """
        epsilon_r, sigma = component_properties(
            material=material, epsilon_r=epsilon_r, sigma=sigma
        )
        return components.Triangle(
            grid=self.grid,
            position=position,
            side_length=side_length,
            epsilon_r=epsilon_r,
            sigma=sigma,
            facecolor=facecolor,
            edgecolor=edgecolor,
            alpha=alpha,
            rotation=rotation,
        )

    @add_to_component
    def add_lens(
        self,
        *,
        position,
        curvature,
        width,
        material=None,
        epsilon_r=None,
        sigma=None,
        facecolor="lightblue",
        edgecolor="blue",
        alpha=0.3,
        rotation=0.0,
    ) -> components.Lens:
        """Add a dielectric lens.

        Parameters
        ----------
        position : tuple
            Physical (x, y) lengths, axis names, or percentages of the sampled extent.
        curvature : quantity
            Radius of curvature of the lens surfaces. For example, 1 micrometer.
        width : quantity
            Physical width. For example, 1 micrometer.
        material : Material, optional
            Reusable lossless dielectric. Alternatively supply epsilon_r and sigma.
        epsilon_r : float, optional
            Relative permittivity inside the component, dimensionless.
        sigma : quantity
            Material conductivity in S/m. Defaults to zero.
        facecolor : color
            Matplotlib fill or marker color.
        edgecolor : color
            Edge color accepted by the native model.
        alpha : float
            Appearance opacity between zero and one.
        rotation : float
            Rotation angle in degrees.

        Returns
        -------
        Lens
            Configured object on the experiment grid.
        """
        epsilon_r, sigma = component_properties(
            material=material, epsilon_r=epsilon_r, sigma=sigma
        )
        return components.Lens(
            grid=self.grid,
            position=position,
            curvature=curvature,
            width=width,
            epsilon_r=epsilon_r,
            sigma=sigma,
            facecolor=facecolor,
            edgecolor=edgecolor,
            alpha=alpha,
            rotation=rotation,
        )

    @add_to_component
    def add_grating(
        self,
        *,
        position,
        period,
        duty_cycle,
        num_periods,
        material=None,
        epsilon_r=None,
        sigma=None,
        facecolor="lightblue",
        edgecolor="blue",
        alpha=0.3,
        rotation=0.0,
    ) -> components.Grating:
        """Add a dielectric grating.

        Parameters
        ----------
        position : tuple
            Physical (x, y) lengths, axis names, or percentages of the sampled extent. Marks the start of the first period.
        period : quantity
            Spacing between adjacent grating bars. For example, 1 micrometer.
        duty_cycle : float
            Fraction of each period occupied by a bar, in (0, 1].
        num_periods : int
            Number of grating periods.
        material : Material, optional
            Reusable lossless dielectric. Alternatively supply epsilon_r and sigma.
        epsilon_r : float, optional
            Relative permittivity inside the component, dimensionless.
        sigma : quantity
            Material conductivity in S/m. Defaults to zero.
        facecolor : color
            Matplotlib fill or marker color.
        edgecolor : color
            Edge color accepted by the native model.
        alpha : float
            Appearance opacity between zero and one.
        rotation : float
            Rotation angle in degrees.

        Returns
        -------
        Grating
            Configured object on the experiment grid.
        """
        epsilon_r, sigma = component_properties(
            material=material, epsilon_r=epsilon_r, sigma=sigma
        )
        return components.Grating(
            grid=self.grid,
            position=position,
            period=period,
            duty_cycle=duty_cycle,
            num_periods=num_periods,
            epsilon_r=epsilon_r,
            sigma=sigma,
            facecolor=facecolor,
            edgecolor=edgecolor,
            alpha=alpha,
            rotation=rotation,
        )

    @add_to_component
    def add_ring_resonator(
        self,
        *,
        position,
        inner_radius,
        width,
        material=None,
        epsilon_r=None,
        sigma=None,
        facecolor="lightblue",
        edgecolor="blue",
        alpha=0.3,
        rotation=0.0,
    ) -> components.RingResonator:
        """Add a dielectric ring resonator.

        Parameters
        ----------
        position : tuple
            Physical (x, y) lengths, axis names, or percentages of the sampled extent.
        inner_radius : quantity
            Distance from the ring center to its inner edge. For example, 1 micrometer.
        width : quantity
            Radial thickness of the ring. For example, 1 micrometer.
        material : Material, optional
            Reusable lossless dielectric. Alternatively supply epsilon_r and sigma.
        epsilon_r : float, optional
            Relative permittivity inside the component, dimensionless.
        sigma : quantity
            Material conductivity in S/m. Defaults to zero.
        facecolor : color
            Matplotlib fill or marker color.
        edgecolor : color
            Edge color accepted by the native model.
        alpha : float
            Appearance opacity between zero and one.
        rotation : float
            Rotation angle in degrees.

        Returns
        -------
        RingResonator
            Configured object on the experiment grid.
        """
        epsilon_r, sigma = component_properties(
            material=material, epsilon_r=epsilon_r, sigma=sigma
        )
        return components.RingResonator(
            grid=self.grid,
            position=position,
            inner_radius=inner_radius,
            width=width,
            epsilon_r=epsilon_r,
            sigma=sigma,
            facecolor=facecolor,
            edgecolor=edgecolor,
            alpha=alpha,
            rotation=rotation,
        )

    @add_to_component
    def add_waveguide(
        self,
        *,
        position_0,
        position_1,
        width,
        material=None,
        epsilon_r=None,
        sigma=None,
        facecolor="lightblue",
        edgecolor="blue",
        alpha=0.3,
        rotation=0.0,
    ) -> components.Waveguide:
        """Add a dielectric waveguide.

        Parameters
        ----------
        position_0 : tuple
            Start (x, y) in physical lengths, axis names, or percentages.
        position_1 : tuple
            End (x, y) in physical lengths, axis names, or percentages.
        width : quantity
            Physical width. For example, 1 micrometer.
        material : Material, optional
            Reusable lossless dielectric. Alternatively supply epsilon_r and sigma.
        epsilon_r : float, optional
            Relative permittivity inside the component, dimensionless.
        sigma : quantity
            Material conductivity in S/m. Defaults to zero.
        facecolor : color
            Matplotlib fill or marker color.
        edgecolor : color
            Edge color accepted by the native model.
        alpha : float
            Appearance opacity between zero and one.
        rotation : float
            Rotation angle in degrees.

        Returns
        -------
        Waveguide
            Configured object on the experiment grid.
        """
        epsilon_r, sigma = component_properties(
            material=material, epsilon_r=epsilon_r, sigma=sigma
        )
        return components.Waveguide(
            grid=self.grid,
            position_0=position_0,
            position_1=position_1,
            width=width,
            epsilon_r=epsilon_r,
            sigma=sigma,
            facecolor=facecolor,
            edgecolor=edgecolor,
            alpha=alpha,
            rotation=rotation,
        )

    @add_to_source
    def add_point_source(
        self,
        *,
        position,
        wavelength,
        amplitude,
        edgecolor="red",
        facecolor="red",
        alpha=0.3,
    ) -> source.PointWaveSource:
        """Add a continuous point source at one or more wavelengths.

        Parameters
        ----------
        position : tuple
            Physical (x, y) lengths, axis names, or percentages of the sampled extent.
        wavelength : length or array of lengths
            Vacuum wavelength(s), one per amplitude.
        amplitude : float or 1-D array
            Electric-field amplitude in solver units, one per wavelength.
        edgecolor : color
            Edge color accepted by the native model.
        facecolor : color
            Matplotlib fill or marker color.
        alpha : float
            Appearance opacity between zero and one.

        Returns
        -------
        PointWaveSource
            Configured object on the experiment grid.
        """
        return source.PointWaveSource(
            grid=self.grid,
            position=position,
            wavelength=wavelength,
            amplitude=amplitude,
            edgecolor=edgecolor,
            facecolor=facecolor,
            alpha=alpha,
        )

    @add_to_source
    def add_point_pulse(
        self,
        *,
        position,
        duration,
        amplitude,
        delay=0.0,
        edgecolor="red",
        facecolor="red",
        alpha=0.3,
    ) -> source.PointPulseSource:
        """Add a Gaussian point pulse.

        Parameters
        ----------
        position : tuple
            Physical (x, y) lengths, axis names, or percentages of the sampled extent.
        duration : time
            Time from the pulse peak to its 1/e amplitude.
        amplitude : float
            Peak electric-field amplitude in solver units.
        delay : time
            Time of the pulse peak. Defaults to zero seconds.
        edgecolor : color
            Edge color accepted by the native model.
        facecolor : color
            Matplotlib fill or marker color.
        alpha : float
            Appearance opacity between zero and one.

        Returns
        -------
        PointPulseSource
            Configured object on the experiment grid.
        """
        return source.PointPulseSource(
            grid=self.grid,
            position=position,
            duration=duration,
            amplitude=amplitude,
            delay=delay,
            edgecolor=edgecolor,
            facecolor=facecolor,
            alpha=alpha,
        )

    @add_to_source
    def add_line_source(
        self,
        *,
        position_0,
        position_1,
        wavelength,
        amplitude,
        edgecolor="red",
        facecolor="red",
        alpha=0.3,
    ) -> source.LineWaveSource:
        """Add a continuous line source at one or more wavelengths.

        Parameters
        ----------
        position_0 : tuple
            Start (x, y) in physical lengths, axis names, or percentages.
        position_1 : tuple
            End (x, y) in physical lengths, axis names, or percentages.
        wavelength : length or array of lengths
            Vacuum wavelength(s), one per amplitude.
        amplitude : float or 1-D array
            Electric-field amplitude in solver units, one per wavelength.
        edgecolor : color
            Edge color accepted by the native model.
        facecolor : color
            Matplotlib fill or marker color.
        alpha : float
            Appearance opacity between zero and one.

        Returns
        -------
        LineWaveSource
            Configured object on the experiment grid.
        """
        return source.LineWaveSource(
            grid=self.grid,
            position_0=position_0,
            position_1=position_1,
            wavelength=wavelength,
            amplitude=amplitude,
            edgecolor=edgecolor,
            facecolor=facecolor,
            alpha=alpha,
        )

    @add_to_source
    def add_line_pulse(
        self,
        *,
        position_0,
        position_1,
        duration,
        amplitude,
        delay=0.0,
        edgecolor="red",
        facecolor="red",
        alpha=0.3,
    ) -> source.LinePulseSource:
        """Add a Gaussian line pulse.

        Parameters
        ----------
        position_0 : tuple
            Start (x, y) in physical lengths, axis names, or percentages.
        position_1 : tuple
            End (x, y) in physical lengths, axis names, or percentages.
        duration : time
            Time from the pulse peak to its 1/e amplitude.
        amplitude : float
            Peak electric-field amplitude in solver units.
        delay : time
            Time of the pulse peak. Defaults to zero seconds.
        edgecolor : color
            Edge color accepted by the native model.
        facecolor : color
            Matplotlib fill or marker color.
        alpha : float
            Appearance opacity between zero and one.

        Returns
        -------
        LinePulseSource
            Configured object on the experiment grid.
        """
        return source.LinePulseSource(
            grid=self.grid,
            position_0=position_0,
            position_1=position_1,
            duration=duration,
            amplitude=amplitude,
            delay=delay,
            edgecolor=edgecolor,
            facecolor=facecolor,
            alpha=alpha,
        )

    @add_to_detector
    def add_point_detector(
        self,
        *,
        position,
        coherent=True,
        facecolor="green",
        edgecolor="green",
        alpha=0.8,
        rotation=0.0,
    ) -> PointDetector:
        """Sample the electric field at one grid cell.

        Parameters
        ----------
        position : tuple
            Physical (x, y) lengths, axis names, or percentages of the sampled extent.
        coherent : bool
            Keep signed samples in detector.data, or magnitudes when False.
        facecolor : color
            Matplotlib fill or marker color.
        edgecolor : color
            Edge color accepted by the native model.
        alpha : float
            Appearance opacity between zero and one.
        rotation : float
            Rotation angle in degrees.

        Returns
        -------
        PointDetector
            Configured object on the experiment grid.
        """
        return PointDetector(
            grid=self.grid,
            position=position,
            coherent=coherent,
            facecolor=facecolor,
            edgecolor=edgecolor,
            alpha=alpha,
            rotation=rotation,
        )

    def add_field_monitor(
        self, *, wavelengths, position_0=("left", "bottom"), position_1=("right", "top")
    ) -> FieldMonitor:
        """Accumulate complex Ez at selected wavelengths on a rectangle.

        Parameters
        ----------
        wavelengths : length quantity
            Scalar or 1-D array of positive vacuum wavelengths.
        position_0, position_1 : tuple
            Opposite (x, y) corners, inclusive. Defaults to the full grid.

        Returns
        -------
        FieldMonitor
            Pass this handle to result.field_map after running.
        """
        monitor = field_monitor(
            grid=self.grid,
            wavelengths=wavelengths,
            position_0=position_0,
            position_1=position_1,
        )
        self.field_monitors.append(monitor)
        return monitor

    @add_to_source
    def add_guided_mode_source(
        self,
        *,
        position_0,
        position_1,
        wavelength,
        mode_index=0,
        direction=1,
        power=1 * ureg.watt / ureg.meter,
    ) -> GuidedModeSource:
        """Launch a continuous guided Ez eigenmode across an axis-aligned section.

        Parameters
        ----------
        position_0, position_1 : tuple
            Ends of the transverse aperture in the cladding of a lossless,
            locally uniform guide. The electric profile vanishes at both ends.
        wavelength : length quantity
            Vacuum wavelength.
        mode_index : int, optional
            Zero for the fundamental, then successive bound modes.
        direction : {-1, 1}, optional
            Travel along signed x for vertical sections or signed y for horizontal ones.
        power : quantity, optional
            Forward incident power per out-of-plane length, in W/m.

        Returns
        -------
        GuidedModeSource
            Handle for result.guided_mode. The profile is solved at each run.
        """
        return GuidedModeSource(
            grid=self.grid,
            position_0=position_0,
            position_1=position_1,
            wavelength=wavelength,
            mode_index=mode_index,
            direction=direction,
            power=power,
        )

    def add_flux_box(self, *, lower, upper) -> tuple[FluxMonitor, ...]:
        """Record outward flux on a rectangle enclosing a scatterer.

        Parameters
        ----------
        lower, upper : tuple
            Lower left and upper right (x, y) corners in grid coordinates.
            Keep the source outside and use a homogeneous exterior.

        Returns
        -------
        tuple of FluxMonitor
            Left, right, bottom and top edges with outward normals.
        """
        left, bottom = lower
        right, top = upper
        edges = tuple(
            FluxMonitor(grid=self.grid, position_0=start, position_1=end, normal=normal)
            for start, end, normal in (
                (lower, (left, top), -1),
                ((right, bottom), upper, 1),
                (lower, (right, bottom), -1),
                ((left, top), upper, 1),
            )
        )
        if (
            edges[0].p0.x_index >= edges[1].p0.x_index
            or edges[2].p0.y_index >= edges[3].p0.y_index
        ):
            raise ValueError("Flux box corners must increase along both axes.")
        self.flux_monitors.extend(edges)
        return edges

    def add_flux_monitor(
        self,
        *,
        position_0,
        position_1,
        normal=1,
    ) -> FluxMonitor:
        """Record power flux along an axis-aligned line.

        Parameters
        ----------
        position_0 : tuple
            Start (x, y) in physical lengths, axis names, or percentages.
        position_1 : tuple
            End (x, y) in physical lengths, axis names, or percentages.
        normal : int
            Orientation (+1 or -1) along x for vertical lines or y for horizontal lines.

        Returns
        -------
        FluxMonitor
            Configured object on the experiment grid.
        """
        monitor = FluxMonitor(
            grid=self.grid,
            position_0=position_0,
            position_1=position_1,
            normal=normal,
        )
        self.flux_monitors.append(monitor)
        return monitor

    def get_sigma(self) -> Tuple[numpy.ndarray, numpy.ndarray]:
        """
        Retrieve the sigma values for the PML.

        Returns
        -------
        tuple[numpy.ndarray, numpy.ndarray]
            Conductivity meshes for the x and y directions.
        """
        if self.pml is not None:
            sigma_x, sigma_y = self.pml.sigma_x.copy(), self.pml.sigma_y.copy()
        else:
            zero_conductivity = ureg.siemens / ureg.meter
            sigma_x = numpy.zeros(self.grid.shape) * zero_conductivity
            sigma_y = numpy.zeros(self.grid.shape) * zero_conductivity

        for component in self.components:
            component.add_to_sigma_mesh(sigma_x)
            component.add_to_sigma_mesh(sigma_y)

        return sigma_x, sigma_y

    def get_epsilon(self) -> numpy.ndarray:
        """
        Construct the epsilon mesh with contributions from all components.

        Returns
        -------
        numpy.ndarray
            The epsilon mesh.
        """
        epsilon_r_mesh = numpy.ones(self.grid.shape)
        for component in self.components:
            component.add_to_epsilon_r_mesh(epsilon_r_mesh)

        return epsilon_r_mesh * Physics.epsilon_0

    def run(
        self,
        *,
        duration=None,
        store_fields: bool = True,
        store_every: int = 1,
        field_every=None,
        detector_every=None,
        field_path=None,
    ) -> SimulationResult:
        """Execute this setup and return a SimulationResult.

        duration accepts a positive physical time and overrides the grid step
        count for this run. The final solver time reaches duration within one step.

        Set store_fields=False to keep measurements without a field history. store_every is
        the default cadence; field_every and detector_every override it
        independently. field_path writes fields directly to a new .npy file
        with a coordinate/timestamp sidecar. Existing files are never replaced.
        Legacy Ez_t, recorded_time_stamp and detector.data remain available.
        See execution.run for parameter details.
        """
        from LightWave2D.execution import run

        return run(
            self,
            duration=duration,
            store_fields=store_fields,
            store_every=store_every,
            field_every=field_every,
            detector_every=detector_every,
            field_path=field_path,
        )

    def _require_field_history(self) -> numpy.ndarray:
        if self.Ez_t is None:
            raise RuntimeError(
                "No field history was stored. Re-run with store_fields=True to plot or render fields."
            )
        return self.Ez_t

    @wraps(visualization.plot_frame)
    def plot_frame(self, *args, **kwargs):
        self._require_field_history()
        return self.result.plot_frame(*args, **kwargs)

    @wraps(visualization.render_propagation)
    def render_propagation(self, *args, **kwargs):
        self._require_field_history()
        return self.result.render_propagation(*args, **kwargs)
