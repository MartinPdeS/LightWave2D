"""Benchmark the planar-pulse fixture with the currently installed native solver.

Run from a source checkout, before and after rebuilding the solver:
    OMP_NUM_THREADS=1 python tools/benchmark_solver.py

Times include setup and detector recording. No field history is allocated.
Use the same interpreter, build type, and thread count for comparisons.
"""

import argparse
from pathlib import Path
import runpy
import numpy as np
import statistics
import time


def main():
    """Report warm timings and verify repeatable output for each grid."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument(
        "--cpml", type=int, default=0, help="CPML cells per edge (default disabled)"
    )
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    fixture = runpy.run_path(
        str(
            Path(__file__).resolve().parents[1]
            / "tests"
            / "physics"
            / "test_physics_accuracy.py"
        )
    )["plane"]
    for spacing in (1.0, 0.5):
        _, expected = fixture(spacing, cpml=args.cpml)
        if not np.isfinite(expected).all():
            raise ValueError("Non-finite detector output.")
        durations = []
        for _ in range(args.repeats):
            start = time.perf_counter()
            _, actual = fixture(spacing, cpml=args.cpml)
            durations.append(time.perf_counter() - start)
            np.testing.assert_array_equal(actual, expected)
        updates = int(260 / spacing) * (len(expected) + 5) * len(expected)
        median = statistics.median(durations)
        print(
            f"dx={spacing:g}: median={median:.4f}s, range={min(durations):.4f}–{max(durations):.4f}s, {updates / median / 1e6:.1f} Mcells/s ({args.repeats} runs)"
        )


if __name__ == "__main__":
    main()
