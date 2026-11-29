"""Stored outputs of one simulation, independent of subsequent runs."""

from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import Any
import numpy as np
from LightWave2D import visualization
from LightWave2D.field_maps import FieldMap
from LightWave2D.guided_modes import GuidedMode
from LightWave2D.monitors import FieldSpectrum, FluxRecord, fourier


@dataclass(frozen=True, kw_only=True)
class DetectorTrace:
    """Point samples from one simulation run.

    Attributes
    ----------
    time : quantity
        Physical detector timestamps of shape (n_samples,).
    ez : numpy.ndarray
        Signed electric field in solver units, of shape (n_samples,).
        This is a view of the corresponding column in the run's detector_data.
    """

    time: Any
    ez: np.ndarray

    def spectrum(self, *, window="hann") -> FieldSpectrum:
        """Compute the one-sided spectrum of this signed detector trace.

        Parameters
        ----------
        window : {"hann", "boxcar"}
            Window applied to the uniformly spaced time samples.

        Returns
        -------
        FieldSpectrum
            Frequencies in Hz and complex amplitudes in solver units.
        """
        frequency, amplitude = fourier(self.ez, self.time, window)
        return FieldSpectrum(frequency, amplitude)


@dataclass(frozen=True)
class SimulationResult:
    """One run's field history, timestamps, and detector samples.

    ``detector_data`` has shape (detector samples, detectors), in insertion order,
    with ``detector_time_stamp`` timestamps. ``recorded_time_stamp`` belongs to
    field frames and may have a different cadence. ``flux`` holds FluxRecords.
    ``Ez_t`` is a NumPy array or disk-backed memmap, or None for detector-only runs. Arrays are owned by this run and
    remain available when the experiment runs again. Geometry overlays retain
    references to the configured objects; array contents remain user-editable.
    """

    Ez_t: np.ndarray | None
    recorded_time_stamp: Any
    detector_data: np.ndarray
    grid: Any
    components: tuple = ()
    sources: tuple = ()
    detectors: tuple = ()

    detector_time_stamp: Any = None
    flux: tuple = ()
    field_path: Any = None
    flux_monitors: tuple = ()
    _field_maps: dict = field(default_factory=dict, repr=False)
    _guided_modes: dict = field(default_factory=dict, repr=False)

    def field_map(self, monitor) -> FieldMap:
        """Look up a streamed field map from this run.

        Parameters
        ----------
        monitor : FieldMonitor
            Handle returned by add_field_monitor before the run.

        Returns
        -------
        FieldMap
            Complex amplitudes with axes (wavelength, x, y) and physical coordinates.
        """
        try:
            return self._field_maps[monitor]
        except KeyError:
            raise ValueError(
                "This field monitor was not recorded in this result."
            ) from None

    def guided_mode(self, source) -> GuidedMode:
        """Look up the incident eigenmode used by this run.

        Parameters
        ----------
        source : GuidedModeSource
            Handle returned by add_guided_mode_source before the run.

        Returns
        -------
        GuidedMode
            Transverse positions, normalized peak electric field and effective index.
        """
        try:
            return self._guided_modes[source]
        except KeyError:
            raise ValueError(
                "This guided source was not used in this result."
            ) from None

    def trace(self, detector) -> DetectorTrace:
        """Look up a point detector's signed field and time axis for this run.

        Parameters
        ----------
        detector : PointDetector
            Object returned by this experiment's add_point_detector method.

        Returns
        -------
        DetectorTrace
            Samples at the detector cadence, including for detector-only runs.
            The signed field is available even for magnitude-mode detectors.

        Raises
        ------
        ValueError
            If the detector was not recorded in this result.
        """
        try:
            column = self.detectors.index(detector)
        except ValueError:
            raise ValueError(
                "This point detector was not recorded in this result."
            ) from None
        return DetectorTrace(
            time=self.detector_time_stamp, ez=self.detector_data[:, column]
        )

    def flux_record(self, monitor) -> FluxRecord:
        """Retrieve the flux samples for a monitor in this run.

        Parameters
        ----------
        monitor : FluxMonitor
            Object returned by add_flux_monitor before this run.

        Returns
        -------
        FluxRecord
            Centered electric and magnetic samples and their time coordinates.
        """
        try:
            index = self.flux_monitors.index(monitor)
        except ValueError:
            raise ValueError(
                "This flux monitor was not recorded in this result."
            ) from None
        return self.flux[index]

    def detector_spectrum(self, detector=0, *, window="hann"):
        """Return Hz bins and complex field amplitudes for a detector or column."""
        if isinstance(detector, (int, np.integer)):
            trace = DetectorTrace(
                time=self.detector_time_stamp, ez=self.detector_data[:, detector]
            )
        else:
            trace = self.trace(detector)
        return trace.spectrum(window=window)

    @classmethod
    def from_experiment(
        cls,
        experiment,
        detector_data,
        *,
        detector_time_stamp=None,
        flux=(),
        field_maps=None,
        guided_modes=None,
        field_path=None,
    ):
        grid = SimpleNamespace(
            x_stamp=experiment.grid.x_stamp.copy(),
            y_stamp=experiment.grid.y_stamp.copy(),
        )
        return cls(
            experiment.Ez_t,
            experiment.recorded_time_stamp.copy(),
            detector_data,
            grid,
            tuple(experiment.components),
            tuple(experiment.sources),
            tuple(experiment.detectors),
            (
                detector_time_stamp
                if detector_time_stamp is not None
                else experiment.recorded_time_stamp.copy()
            ),
            flux,
            field_path,
            tuple(experiment.flux_monitors),
            field_maps or {},
            guided_modes or {},
        )

    @classmethod
    def load_fields(cls, path):
        """Reopen disk-backed fields and coordinate metadata read-only.

        Detector signals and geometry overlays are not stored in this format.
        Missing metadata indicates an incomplete recording.
        """
        from pathlib import Path
        from TypedUnit import ureg

        path = Path(path).resolve()
        with np.load(str(path) + ".metadata.npz", allow_pickle=False) as metadata:
            times = metadata["time_seconds"] * ureg.second
            grid = SimpleNamespace(
                x_stamp=metadata["x_meters"] * ureg.meter,
                y_stamp=metadata["y_meters"] * ureg.meter,
            )
        fields = np.load(path, mmap_mode="r", allow_pickle=False)
        if fields.shape != (len(times), len(grid.x_stamp), len(grid.y_stamp)):
            raise ValueError("Field data and metadata shapes do not match.")
        return cls(
            fields,
            times,
            np.empty((len(times), 0)),
            grid,
            detector_time_stamp=times,
            field_path=path,
        )

    def _require_field_history(self):
        if self.Ez_t is None:
            raise RuntimeError(
                "No field history was stored. Re-run with store_fields=True to plot or render fields."
            )
        return self.Ez_t

    plot_frame = visualization.plot_frame
    render_propagation = visualization.render_propagation
