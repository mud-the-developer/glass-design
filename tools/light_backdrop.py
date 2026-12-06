#!/usr/bin/env python3
"""Generate the authored 16:9 light-slide field (NumPy and Pillow)."""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image


BASE = (225, 230, 233)  # #E1E6E9, also the slide's native fallback fill


def mint_backdrop(width=1920, height=1080):
    """Two soft folds in a mint veil over blue-gray; no source image is sampled."""
    x = np.linspace(-1, 1, width, dtype=np.float32)[None, :]
    y = np.linspace(-1, 1, height, dtype=np.float32)[:, None]
    # Warp the fields before drawing the folds. Their widths and visibility
    # vary along their paths; there are no parallel strokes or repeated tiles.
    u = x + .12 * np.sin(2.8 * y + 1.9 * x) + .05 * np.sin(5.1 * y - 2.4 * x)
    v = y + .26 * np.sin(3.2 * u - .7) + .07 * np.sin(7.2 * u + 2.3 * y)
    near = v - .22 + .17 * u + .11 * np.sin(4.6 * y + u)
    far = v - .02 - .32 * u - .14 * np.sin(3.2 * y - u)
    left = np.exp(-((u + .46) / .78) ** 2)
    right = np.exp(-((u - .73) / .60) ** 2)
    veil = left * (.60 * np.exp(-(near / .37) ** 2) +
                   .34 * np.exp(-(near / (.055 + .052 * (u + 1))) ** 2))
    veil += right * (.64 * np.exp(-(far / .31) ** 2) +
                     .30 * np.exp(-(far / .075) ** 2))
    light = left * np.exp(-((near + .19) / .12) ** 2)
    light += .72 * right * np.exp(-((far - .15) / .11) ** 2)
    # Sub-level monochrome dither breaks up 8-bit contour bands without adding
    # visible surface grain. The seed fixes this particular reference image.
    dither = np.random.default_rng(17).random((height, width), dtype=np.float32) - .5
    pixels = np.empty((height, width, 3), dtype=np.uint8)
    for channel, (base, shade, gleam) in enumerate(zip(BASE, (-22, -7, -15), (5, 6, 5))):
        pixels[..., channel] = np.rint(base + shade * veil + gleam * light + dither)
    return Image.fromarray(pixels)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='Destination PNG path')
    path = parser.parse_args().output
    path.parent.mkdir(parents=True, exist_ok=True)
    mint_backdrop().save(path, format='PNG', optimize=True)


if __name__ == '__main__':
    main()
