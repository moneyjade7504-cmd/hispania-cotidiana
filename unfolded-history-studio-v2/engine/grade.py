"""Whole-frame look for the Historical Ink Animatic V1 standard.

Project key  "grade": {"type": "ink", ...}  (all fields optional):
  ink, paper      duotone ends (default #292929 / #E9E5DB, the kit's Ink Black / Warm Paper)
  sat             share of the original colour kept on top of the duotone (0 = pure duotone)
  contrast        midtone contrast of the duotone curve
  lines           strength of the charcoal edge darkening (0 = off)
  grain           paper grain amplitude; the grain is static (paper does not crawl)
  vignette        edge darkening
  boil            >0: grain pattern shifts every `boil` frames (hand-drawn "boil"); 0 = static
Frames are graded after all layers and on-screen text, before subtitles.
"""
import numpy as np
from PIL import Image

try:
    import cv2
except ImportError:  # edge lines need OpenCV; the rest works without it
    cv2 = None


def _hex(c):
    c = c.lstrip('#'); return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


class InkGrade:
    def __init__(self, cfg, w, h):
        self.ink, self.paper = _hex(cfg.get('ink', '#292929')), _hex(cfg.get('paper', '#E9E5DB'))
        self.sat, self.contrast = cfg.get('sat', .38), cfg.get('contrast', 1.15)
        self.lines, self.vig, self.boil = cfg.get('lines', .45), cfg.get('vignette', .16), cfg.get('boil', 0)
        rng = np.random.default_rng(cfg.get('seed', 7)); amp = cfg.get('grain', .045)
        def paper_tex():
            fine = rng.normal(0, 1, (h, w)).astype(np.float32)
            coarse = rng.normal(0, 1, (h // 24 + 2, w // 24 + 2)).astype(np.float32)
            coarse = np.asarray(Image.fromarray(coarse).resize((w, h), Image.Resampling.BICUBIC))
            if cv2 is not None: fine = cv2.GaussianBlur(fine, (0, 0), .8)
            t = .55 * fine / (fine.std() + 1e-6) + .45 * coarse / (coarse.std() + 1e-6)
            return (1 + amp * t)[..., None]
        self.tex = [paper_tex() for _ in range(3 if self.boil else 1)]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        q = ((xx / w - .5) ** 2 + (yy / h - .5) ** 2) / .5
        self.vmask = (1 - self.vig * q ** 1.4)[..., None]

    def apply(self, frame, index=0):
        a = np.asarray(frame.convert('RGB')).astype(np.float32) / 255
        L = a @ np.array([.299, .587, .114], np.float32)
        c = np.clip(.5 + (L - .5) * self.contrast, 0, 1)
        c = c * c * (3 - 2 * c) * .35 + c * .65  # gentle S-curve
        out = self.ink + (self.paper - self.ink) * c[..., None]
        out += self.sat * (a - L[..., None])  # muted accent: keep a little of the original hue
        if self.lines and cv2 is not None:
            g = cv2.GaussianBlur(L, (0, 0), 1.0)
            e = cv2.morphologyEx(g, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
            e = np.clip((e - .06) * 4.0, 0, 1)
            out *= (1 - self.lines * e)[..., None]
        out *= self.tex[(index // self.boil) % len(self.tex) if self.boil else 0] * self.vmask
        return Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8))


def make_grade(cfg, w, h):
    if not cfg: return None
    if cfg.get('type', 'ink') == 'ink': return InkGrade(cfg, w, h)
    raise ValueError(f"unknown grade type {cfg.get('type')}")
