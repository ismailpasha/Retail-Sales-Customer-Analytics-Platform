"""Paths and colours used in the project."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEANED = ROOT / "data" / "cleaned"
IMAGES = ROOT / "images"

# Olist is a Brazilian marketplace, so money values are in reais.
CURRENCY = "R$"

NAVY = "#0B3D2E"  # deep green, different from my e-commerce project
TEAL = "#1B8A5A"
AMBER = "#F2C230"
CORAL = "#D95D5D"
SLATE = "#5B6B7A"
BG = "#F4F6F0"
GRID = "#DCE5DA"
