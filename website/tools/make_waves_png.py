#!/usr/bin/env python3
"""Make a transparent emerald-waves PNG from the original dark wave art.

The source is a near-black field with bright emerald/teal waves in the
top-right and bottom-left corners. We turn the field transparent and keep the
waves as soft emerald strokes (alpha from luminance), so the PNG composites
cleanly over a pure-white web page and reproduces the deck's corner motif.
"""
import sys
import numpy as np
from PIL import Image, ImageFilter

SRC = sys.argv[1] if len(sys.argv) > 1 else "/tmp/orig_media/image4.jpg"
DST = sys.argv[2] if len(sys.argv) > 2 else "waves.png"

# emerald ramp: faint glow -> core
LO = np.array([167, 243, 208], dtype=np.float32)   # emerald-200
HI = np.array([16, 185, 129], dtype=np.float32)     # emerald-500

im = Image.open(SRC).convert("RGB").filter(ImageFilter.GaussianBlur(0.6))
arr = np.asarray(im, dtype=np.float32) / 255.0
lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]

# alpha: field (low lum) -> transparent; waves -> present but soft
a = np.clip((lum - 0.04) / 0.58, 0, 1) ** 1.05
alpha = (a * 0.95 * 255).astype(np.uint8)

# color ramp by intensity
t = np.clip(lum / 0.7, 0, 1)[..., None]
rgb = (LO * (1 - t) + HI * t).astype(np.uint8)

out = np.dstack([rgb, alpha])
Image.fromarray(out, "RGBA").save(DST)
print("wrote", DST, Image.open(DST).size)
