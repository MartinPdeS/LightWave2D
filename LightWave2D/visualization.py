"""Matplotlib views for experiment geometry and stored simulation results."""

from typing import Optional, Union, List
import logging
import numpy
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import matplotlib.ticker as ticker
from matplotlib.contour import ContourSet
from matplotlib.patches import Patch
from LightWave2D import colormaps
from LightWave2D.helper import plot_helper
from TypedUnit import ureg

LOGGER = logging.getLogger(__name__)


@plot_helper
def plot(
    self,
    ax: plt.Axes,
) -> None:
    """Draw the simulation layout and identify its geometry and monitors.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Axes on which to draw the layout in meter coordinates.
    """
    legend_entries = {}
    if self.pml:
        self.pml.add_to_ax(ax)
        legend_entries["absorbing layer (PML)"] = Patch(facecolor="gray")

    for component in self.components:
        artist = component.add_to_ax(ax)
        if isinstance(artist, ContourSet):
            # Filled contours need a patch proxy for Matplotlib's legend.
            handles, _ = artist.legend_elements()
            label = type(component).__name__
            legend_entries.setdefault(label, handles[0])

    for component in [
        *self.sources,
        *self.detectors,
        *getattr(self, "flux_monitors", ()),
        *getattr(self, "field_monitors", ()),
    ]:
        LOGGER.debug("Plotting %s", type(component).__name__)
        component.add_to_ax(ax)

    handles, labels = ax.get_legend_handles_labels()
    for handle, label in zip(handles, labels):
        legend_entries.setdefault(label, handle)
    if legend_entries:
        ax.legend(legend_entries.values(), legend_entries.keys())
    ax.autoscale_view()


def _field_axes(*, ax):
    """Label meter-based plot coordinates in micrometers, including overlays."""
    unit = ureg.micrometer
    meters_per_unit = (1 * unit).to("meter").magnitude
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_formatter(
            ticker.FuncFormatter(lambda meters, _: f"{meters / meters_per_unit:g}")
        )
    ax.set(
        xlabel=f"x position [{unit:~}]", ylabel=f"y position [{unit:~}]", aspect="equal"
    )


def _field_label(*, quantity):
    """Return the color scale label for a supported field quantity."""
    if quantity == "ez":
        return "Signed Ez (solver units)"
    if quantity == "abs_ez":
        return "|Ez| (solver units)"
    raise ValueError("quantity must be 'ez' or 'abs_ez'.")


def plot_frame(
    self,
    frame_number: Optional[int] = None,
    enhance_contrast: float = 1,
    show_intensity: bool = False,
    colormap: Optional[Union[str, object]] = colormaps.polytechnique_blue_black_red,
    *,
    time=None,
    quantity=None,
) -> plt.Figure:
    """
    Plot a specific frame from the FDTD simulation.

    This method visualizes the electric field distribution for a specified frame, including
    the components, sources, and detectors present in the simulation.

    Parameters
    ----------
    frame_number : int
        Stored frame index (negative indices count from the end). Supply either
        frame_number or time.
    enhance_contrast : float, optional
        The maximum scale factor for the color limits of the field. Default is 1.
    show_intensity : bool, optional
        Compatibility alias for quantity="abs_ez" when True.
    time : quantity, optional
        Physical time. Selects the nearest stored frame, including the nearest
        endpoint outside the recording. Ties select the earlier frame.
    quantity : {"ez", "abs_ez"}, optional
        Signed field (default) or absolute field magnitude.
    colormap : Optional[Union[str, object]], optional
        The colormap used for visualization. Default is a blue-black-red colormap from the Polytechnique collection.
    """
    field_history = self._require_field_history()
    if (time is None) == (frame_number is None):
        raise ValueError("Specify exactly one of frame_number or time.")
    if time is not None:
        if not hasattr(time, "to"):
            raise TypeError("time must be a physical time quantity.")
        seconds = time.to("second").magnitude
        if numpy.ndim(seconds) != 0 or not numpy.isfinite(seconds):
            raise ValueError("time must be a finite scalar.")
        frame_number = int(
            numpy.argmin(abs(self.recorded_time_stamp.to("second").magnitude - seconds))
        )
    if quantity is None:
        quantity = "abs_ez" if show_intensity else "ez"
    if show_intensity and quantity != "abs_ez":
        raise ValueError("show_intensity=True requires quantity='abs_ez'.")
    label = _field_label(quantity=quantity)
    data = field_history[frame_number].T
    if quantity == "abs_ez":
        data = abs(data)
    figure, ax = plt.subplots(1, 1)
    _field_axes(ax=ax)
    ax.set_title(f"time: {self.recorded_time_stamp[frame_number]:.6g}")
    image = ax.pcolormesh(
        self.grid.x_stamp.to("meter").magnitude,
        self.grid.y_stamp.to("meter").magnitude,
        data,
        cmap=colormap,
    )

    for component in [
        *self.components,
        *self.sources,
        *self.detectors,
        *getattr(self, "flux_monitors", ()),
    ]:
        component.add_to_ax(ax)

    vmin, vmax = image.get_clim()
    max_diff = max(abs(vmin), abs(vmax)) / enhance_contrast
    max_diff = max_diff or 1.0
    image.set_clim(0 if quantity == "abs_ez" else -max_diff, max_diff)

    figure.colorbar(image, ax=ax, label=label)

    return figure


def render_propagation(
    self,
    skip_frame: int = 10,
    enhance_contrast: float = 1,
    auto_adjust_clim: bool = False,
    fps: int = 10,
    save_as: Optional[str] = None,
    show: bool = True,
    colormap: Optional[Union[str, object]] = colormaps.blue_black_red,
    *,
    quantity="ez",
) -> animation.FuncAnimation:
    """
    Render an animation of the field propagation.

    This method sets up the scene, initializes the field display, and creates
    an animation showing the evolution of the field over time.

    Parameters
    ----------
    quantity : {"ez", "abs_ez"}, optional
        Signed field or absolute field magnitude.
    skip_frame : int, optional
        The number of time steps to skip between frames in the animation. Default is 10.
    enhance_contrast : float, optional
        The maximum scale factor for the color limits of the field amplitude. Default is 1.
    auto_adjust_clim : bool, optional
        If True, automatically adjusts color limits based on field amplitude for each frame. Default is False.
    fps : int, optional
        The frames per second for the animation. Default is 10.
    colormap : Optional[Union[str, object]], optional
        The colormap used for visualizing the data. Default is a predefined blue-black-red colormap.
    save_as : Optional[str], optional
        If provided, saves the animation to the specified file. Default is None.
    show : bool, optional
        If True, displays the animation after rendering. Default is True.

    Returns
    -------
    animation.FuncAnimation
        The animation object that can be displayed or saved.
    """
    field_history = self._require_field_history()
    if not isinstance(skip_frame, int) or skip_frame < 1:
        raise ValueError("skip_frame must be a positive integer.")
    if not isinstance(fps, (int, float)) or fps <= 0:
        raise ValueError("fps must be positive.")
    if field_history.shape[0] == 0:
        raise RuntimeError("Cannot render an empty field history.")
    label = _field_label(quantity=quantity)
    frame_indexes = numpy.arange(0, len(field_history), skip_frame)
    LOGGER.debug(
        "Rendering %d frames from %d stored fields (skip_frame=%d, fps=%s)",
        frame_indexes.size,
        len(field_history),
        skip_frame,
        fps,
    )
    figure, ax = plt.subplots(1, 1)

    _field_axes(ax=ax)

    # Initialize the field display
    initial_field = numpy.zeros(field_history[0].shape).T
    field_artist = ax.pcolormesh(
        self.grid.x_stamp.to("meter").magnitude,
        self.grid.y_stamp.to("meter").magnitude,
        initial_field,
        cmap=colormap,
    )

    figure.colorbar(field_artist, ax=ax, label=label)
    title = ax.text(
        x=0.85, y=0.9, s="", transform=ax.transAxes, ha="center", color="white"
    )

    # Store all artists for updating
    artist_list = [field_artist]

    # Add other components to the axis and their artists to the list
    for component in self.components:
        artist_list.append(component.add_to_ax(ax))

    max_amplitude = (
        max(float(numpy.max(numpy.abs(frame))) for frame in field_history)
        / enhance_contrast
    )
    max_amplitude = max_amplitude or 1.0
    field_artist.set_clim(0 if quantity == "abs_ez" else -max_amplitude, max_amplitude)

    def update(frame) -> List:
        """
        Update function for the animation; called for each frame.

        Parameters
        ----------
        frame : int
            The current frame number.

        Returns
        -------
        List
            A list of updated artists for the animation.
        """
        time = self.recorded_time_stamp[frame]
        field_t = field_history[frame].T
        if quantity == "abs_ez":
            field_t = abs(field_t)
        field_artist.set_array(field_t)

        if auto_adjust_clim:
            max_amplitude = abs(field_t).max() / enhance_contrast
            max_amplitude = max_amplitude or 1.0
            field_artist.set_clim(
                0 if quantity == "abs_ez" else -max_amplitude, max_amplitude
            )

        title.set_text(f"time: {time:.1e}")

        return (
            *artist_list,
            title,
        )

    def init_func():
        """
        Initialization function for the animation; called at the start.

        Returns
        -------
        Tuple
            A tuple containing the initial field artist and title.
        """
        time = 0
        title.set_text(f"time: {time:.1e}")
        return (
            field_artist,
            title,
        )

    rendered_animation = animation.FuncAnimation(
        fig=figure,
        func=update,
        frames=frame_indexes,
        interval=1000 / fps,
        blit=True,
        init_func=init_func,
    )

    if save_as is not None:
        rendered_animation.save(save_as, writer="pillow", fps=fps)

    if show:
        plt.show()

    return rendered_animation
