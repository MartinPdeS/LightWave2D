"""Matplotlib colormaps for signed fields."""

from matplotlib.colors import LinearSegmentedColormap


blue_black_red = LinearSegmentedColormap.from_list(
    'blue_black_red',
    (
        # Edit this gradient at https://eltos.github.io/gradient/#0:7A90FF-33.9:0025B3-50:000000-75.8:C7030D-100:FF6E75
        (0.000, (0.478, 0.565, 1.000)),
        (0.339, (0.000, 0.145, 0.702)),
        (0.500, (0.000, 0.000, 0.000)),
        (0.758, (0.780, 0.012, 0.051)),
        (1.000, (1.000, 0.431, 0.459))
    )
)

polytechnique_blue_black_red = LinearSegmentedColormap.from_list(
    'poly_red_black_blue',
    (
        # Edit this gradient at https://eltos.github.io/gradient/#41AAE6-000000-B91E32
        (0.000, (0.255, 0.667, 0.902)),
        (0.500, (0.000, 0.000, 0.000)),
        (1.000, (0.725, 0.118, 0.196))
    )
)
