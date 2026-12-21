"""Crop the paper's own figures and tables (Madadi et al. 2013) for the deck, at 400 dpi, white made transparent.

    python3 figs/make_figs.py          needs ../paper_Madadi2013_bank_queuing.pdf (not in the repo: IEEE copyright)
"""
from pathlib import Path

import fitz
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
PAPER = HERE.parents[1] / "paper_Madadi2013_bank_queuing.pdf"
CROPS = {                                   # name: (page, x0, y0, x1, y1) in PDF points
    "paper_fig1": (3, 338, 504, 551, 677),       # Figure 1, conceptual framework
    "paper_tab1": (4, 312, 232, 560, 438),       # Table I, chi-squared test
    "paper_fig2": (5, 62, 212, 306, 631),        # Figure 2, flowchart
    "paper_fig3": (5, 314, 71, 558, 218),        # Figure 3, the WITNESS model
    "paper_tab2": (6, 52, 104, 300, 242),        # Table II, the current bank
    "paper_fig5": (7, 319, 342, 551, 483),       # Figure 5, mean wait per alternative
}


def clear_white(im):
    """Colour to alpha against white: white becomes transparent, colours are kept."""
    a = np.asarray(im.convert("RGB")).astype(float) / 255
    alpha = 1 - a.min(axis=2)
    keep = alpha > 1e-3
    rgb = np.ones_like(a)
    rgb[keep] = 1 - (1 - a[keep]) / alpha[keep][:, None]
    out = np.dstack([np.clip(rgb, 0, 1), alpha])
    return Image.fromarray((out * 255).astype(np.uint8), "RGBA")


if __name__ == "__main__":
    doc = fitz.open(PAPER)
    for name, (pg, *r) in CROPS.items():
        pix = doc[pg - 1].get_pixmap(dpi=400, clip=fitz.Rect(*r))
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        im = clear_white(im) if name != "paper_fig3" else im.convert("RGBA")
        im.save(HERE / f"{name}.png")
        print(name, im.size)
