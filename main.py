#!/usr/bin/env python3
"""Write an original inspired-by perfume recipe to /output/entry.txt.

A 50.00 g bottle at 10% fragrance oils: bright lemon and mint on top,
grapefruit and ginger in the heart, and a heavier cedarwood, sandalwood
and incense base to anchor it. Every weight is weighable on a 0.01 g
kitchen scale, and the amounts are checked to add up before writing.
"""

import os

# (layer, [(note, grams), ...]) -- oils only; alcohol is added below.
PYRAMID = (
    ("Top", (("lemon oil", 0.90), ("mint oil", 0.30))),
    ("Heart", (("grapefruit oil", 0.80), ("ginger oil", 0.40))),
    (
        "Base",
        (
            ("cedarwood oil", 1.10),
            ("sandalwood oil", 1.00),
            ("incense oil", 0.50),
        ),
    ),
)
ALCOHOL_G = 45.00  # perfumer's alcohol, 95% ethanol

OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")
MAX_CHARS = 800  # gate: UTF-8 text of 1 to 800 characters


def layer_line(layer, notes):
    parts = ", ".join(f"{name} {grams:.2f} g" for name, grams in notes)
    return f"{layer}: {parts}"


def build_entry():
    oils_g = sum(grams for _, notes in PYRAMID for _, grams in notes)
    total_g = oils_g + ALCOHOL_G
    strength = oils_g / total_g * 100

    # The recipe must add up and stay at a sensible EDT strength.
    assert round(oils_g, 2) == 5.00, oils_g
    assert round(total_g, 2) == 50.00, total_g
    assert round(strength, 2) == 10.00, strength
    # Base heavier than top or heart, so the woods anchor the citrus.
    layer_totals = [sum(g for _, g in notes) for _, notes in PYRAMID]
    assert layer_totals[2] > layer_totals[0]
    assert layer_totals[2] > layer_totals[1]
    # Mint stays a small share of the finished bottle.
    mint_g = dict(PYRAMID[0][1])["mint oil"]
    assert mint_g / total_g < 0.01

    lines = [
        f"Kitchen Blue — inspired-by, {total_g:.2f} g at {strength:.0f}% "
        "oils: bright citrus-mint over dry woods.",
        *(layer_line(layer, notes) for layer, notes in PYRAMID),
        f"Oils {oils_g:.2f} g + perfumer's alcohol (95% ethanol) "
        f"{ALCOHOL_G:.2f} g = {total_g:.2f} g.",
        "Use FCF or distilled citrus. On a 0.01 g scale, tare a clean "
        "glass bottle and weigh in base, then heart, then top; swirl "
        "1 minute. Add alcohol, cap, shake 30 seconds. Macerate 14 days "
        "in a cool, dark cupboard, shaking daily in week 1. Rest 2 days, "
        "coffee-filter only if cloudy, decant to a spray bottle, store "
        "dark away from heat.",
        "Safety: flammable; keep off eyes and broken skin. Patch test "
        "first: dab a little inside one elbow, wait 24 hours; do not "
        "use if red, itchy or burning.",
    ]
    return "\n".join(lines) + "\n"


def validate(text):
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, must be 1-{MAX_CHARS}")
    for note in (
        "lemon",
        "grapefruit",
        "mint",
        "ginger",
        "cedarwood",
        "sandalwood",
        "incense",
        "Macerate",
        "Patch test",
    ):
        assert note in text, note
    text.encode("utf-8")
    return text


def main():
    os.umask(0o022)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    text = validate(build_entry())
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    try:
        os.chmod(OUTPUT_PATH, 0o644)
    except OSError:
        pass


if __name__ == "__main__":
    main()
