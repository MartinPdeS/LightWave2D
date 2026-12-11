"""
Reopen a field snapshot at a physical time
==========================================

Suppose you want a frame near 25 fs after closing the original analysis
session. Write every eighth field frame to disk, keep dense probe samples
during the run, and check what survives when the field file is reopened.
"""

# sphinx_gallery_thumbnail_number = 2

from pathlib import Path
from tempfile import TemporaryDirectory
import matplotlib.pyplot as plt
import numpy as np
from TypedUnit import ureg
from LightWave2D.experiment import Experiment
from LightWave2D.grid import Grid
from LightWave2D.result import SimulationResult

um = ureg.micrometer
grid = Grid(resolution=0.1 * um, size_x=12 * um, size_y=8 * um)
experiment = Experiment(grid=grid)
experiment.add_point_pulse(
    position=("30%", "center"),
    amplitude=1.0,
    delay=4 * ureg.femtosecond,
    duration=1.5 * ureg.femtosecond,
)
probe = experiment.add_point_detector(position=("60%", "center"))
experiment.add_cpml(thickness=12)

# %%
experiment.plot()

# %%
# A temporary directory makes the example repeatable. For a persistent run,
# supply a new path in your results directory and keep the metadata companion
# beside it. Save the detector trace separately if it is needed later.
with TemporaryDirectory() as directory:
    path = Path(directory) / "pulse.npy"
    original = experiment.run(
        duration=40 * ureg.femtosecond, field_every=8, field_path=path
    )
    reopened = SimulationResult.load_fields(path)
    requested = 25 * ureg.femtosecond
    index = np.argmin(abs(reopened.recorded_time_stamp - requested))
    stored_time = reopened.recorded_time_stamp[index]
    np.testing.assert_array_equal(reopened.Ez_t[index], original.Ez_t[index])
    assert not reopened.Ez_t.flags.writeable
    print(
        f"{len(original.trace(probe).ez)} detector samples; {len(reopened.Ez_t)} field frames"
    )
    print(f"Nearest stored time: {stored_time.to('fs'):.2f~P}")
    reopened.plot_frame(colormap="RdBu_r", time=requested)
    plt.show()
    # Release both memory maps before the temporary files are removed on Windows.
    del reopened, original, experiment

# %%
# The run keeps 171 probe samples and 22 frames. The closest frame to 25 fs
# is at 24.53 fs. The title uses the stored timestamp. Recording fewer frames
# changes the spacing between selectable snapshots. The solver time step and
# the default detector sampling interval stay fixed. The reopened result has
# spatial coordinates and field times, while geometry overlays and detector
# signals belong to the original run.
