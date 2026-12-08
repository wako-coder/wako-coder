"""Recolour the 'default' summary-card theme into a light-blue palette."""
import pathlib, re

SRC = pathlib.Path("profile-summary-card-output/default")
DST = pathlib.Path("charts-lightblue")
DST.mkdir(exist_ok=True)

MAP = {
    "#ffffff": "#EAF4FF",  # card background
    "#e4e2e2": "#BFDBFE",  # border / grid
    "#586e75": "#1E3A8A",  # text, titles, axes
    "#4f5d95": "#1D4ED8",  # PHP
    "#f1e05a": "#60A5FA",  # JavaScript
    "#f7523f": "#3B82F6",  # Blade
    "#f34b7d": "#93C5FD",  # C++
    "#663399": "#2563EB",  # CSS
}

for svg in SRC.glob("*.svg"):
    text = svg.read_text(encoding="utf-8")
    text = re.sub(r"#[0-9a-fA-F]{6}\b", lambda m: MAP.get(m.group(0).lower(), m.group(0)), text)
    (DST / svg.name).write_text(text, encoding="utf-8")
    print("recoloured", svg.name)
