"""
Generate Application Icon (.ico and .png) with embedded resolutions:
16x16, 32x32, 48x48, 64x64, 128x128, 256x256.
"""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

res_dir = Path("resources") / "icons"
res_dir.mkdir(parents=True, exist_ok=True)

size = 256
img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# Outer rounded rectangle (Deep Navy)
navy = (27, 54, 93, 255)
teal = (13, 148, 136, 255)
gold = (217, 160, 32, 255)
white = (255, 255, 255, 255)

# Shield / Base Card
draw.rounded_rectangle([(16, 16), (240, 240)], radius=48, fill=navy)
draw.rounded_rectangle([(24, 24), (232, 232)], radius=40, outline=teal, width=4)

# Emblem Shapes
# Stylized "Rs" / Shield Emblem
draw.ellipse([(78, 60), (178, 160)], fill=teal)
draw.ellipse([(86, 68), (170, 152)], fill=navy)

# Golden Lion / Currency Bar
draw.rounded_rectangle([(70, 150), (186, 172)], radius=8, fill=gold)
draw.rounded_rectangle([(96, 182), (160, 196)], radius=6, fill=gold)

# Save Master PNG
png_path = res_dir / "app_icon.png"
img.save(png_path, format="PNG")

# Save Multi-resolution ICO
ico_path = res_dir / "app_icon.ico"
img.save(
    ico_path,
    format="ICO",
    sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
)

print(f"Generated icon: {ico_path} and {png_path}")
