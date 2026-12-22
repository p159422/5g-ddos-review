"""Fig. 1: correct the label "MTU" to "MTD" in the supplied architecture image
and save it at twice the pixel size for print.
Usage:  python scripts/fix_fig1_label.py <original_image.png>
The letter D of "DRL" in the same box is copied over the letter U of "MTU";
the pixel boxes were measured on the 1344 x 756 original."""
import sys
from PIL import Image

src = sys.argv[1]
im = Image.open(src).convert("RGB")
assert im.size == (1344, 756), "pixel boxes were measured on the 1344 x 756 original"
patch = im.crop((1118, 34, 1132, 57))   # the D of "DRL"
im.paste(patch, (1193, 34))             # over the U of "MTU"
im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
im.save("figures/fig_architecture.png", dpi=(375, 375))
print("saved figures/fig_architecture.png")
