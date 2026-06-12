#!/usr/bin/env python3
"""Generate a 'concept' after-render from real kitchen photos using image processing.
Not AI-generative: white-balance, brighten, lift shadows, lighten dark cabinetry."""
import numpy as np
from PIL import Image, ImageOps, ImageEnhance, ImageFilter

SRC = '/root/.claude/uploads/a55fc8b8-a7c6-58a9-8761-e385889b3700/'
OUT = '/home/user/networking-lab/'


def gray_world_wb(arr, blend=0.35):
    """Mild gray-world white balance, blended to avoid magenta over-correction."""
    a = arr.astype(np.float32)
    means = a.reshape(-1, 3).mean(0)
    g = means.mean()
    scale = np.array([g / max(means[c], 1e-3) for c in range(3)], np.float32)
    scale = 1.0 + (scale - 1.0) * blend  # only partially correct
    a = a * scale
    return np.clip(a, 0, 255)


def desaturate_shadows(arr):
    """Pull dark pixels toward neutral grey to remove warm/magenta colour noise."""
    a = arr.astype(np.float32)
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    # weight: 1 at black, 0 by mid-tones
    w = np.clip((110 - lum) / 110.0, 0, 1)[..., None] * 0.7
    grey = lum[..., None]
    return np.clip(a * (1 - w) + grey * w, 0, 255)


def lift_shadows(arr, amount=0.35):
    """Brighten dark regions more than bright ones (tone curve)."""
    a = arr.astype(np.float32) / 255.0
    # gamma-style lift weighted toward shadows
    lifted = a ** (1.0 - amount)
    return np.clip(lifted * 255.0, 0, 255)


def lighten_wood(arr, strength=0.7):
    """Detect dark reddish-brown wood and lighten/desaturate it toward a soft painted tone."""
    img = Image.fromarray(arr.astype(np.uint8))
    hsv = np.asarray(img.convert('HSV')).astype(np.float32)
    H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    # wood only: warm orange/brown hue, well-saturated, mid value.
    # Tightened to exclude dark maroon walls (V>45) and grey plaster (S>70).
    mask = ((H > 6) & (H < 28) & (S > 70) & (V > 90) & (V < 205)).astype(np.float32)
    mask_img = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))
    m = (np.asarray(mask_img).astype(np.float32) / 255.0) * strength
    # lighten and desaturate only — no hue shift (hue shift caused artifacts)
    newV = V + (238 - V) * 0.5 * m
    newS = S * (1 - 0.45 * m)
    newH = H
    out = np.stack([np.clip(newH, 0, 255), np.clip(newS, 0, 255), np.clip(newV, 0, 255)], -1)
    return np.asarray(Image.fromarray(out.astype(np.uint8), 'HSV').convert('RGB')).astype(np.float32)


def process(path):
    im = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    arr = np.asarray(im).astype(np.float32)
    arr = desaturate_shadows(arr)   # kill colour noise in dark areas (stops magenta blotches)
    arr = lift_shadows(arr, 0.30)
    arr = lighten_wood(arr, 0.6)
    out = Image.fromarray(arr.astype(np.uint8))
    # final polish: airy & clean
    out = ImageEnhance.Brightness(out).enhance(1.08)
    out = ImageEnhance.Contrast(out).enhance(1.06)
    out = ImageEnhance.Color(out).enhance(0.93)
    out = ImageEnhance.Sharpness(out).enhance(1.15)
    return ImageOps.exif_transpose(Image.open(path)).convert('RGB'), out


def side_by_side(before, after, label_path):
    h = 1400
    def fit(i):
        w = int(i.width * h / i.height)
        return i.resize((w, h))
    b, a = fit(before), fit(after)
    gap = 24
    canvas = Image.new('RGB', (b.width + a.width + gap, h), (245, 245, 245))
    canvas.paste(b, (0, 0))
    canvas.paste(a, (b.width + gap, 0))
    canvas.save(label_path, quality=92)


for name, tag in [('8299f2ab-IMG_3399.jpeg', 'view1'), ('4f9ae1b5-IMG_3408.jpeg', 'view2')]:
    before, after = process(SRC + name)
    after.save(f'{OUT}kitchen_after_{tag}.jpg', quality=92)
    side_by_side(before, after, f'{OUT}kitchen_beforeafter_{tag}.jpg')
    print('wrote', tag)
print('done')
