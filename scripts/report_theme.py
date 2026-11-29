"""Colours of the project report: one accent for each phase of the course template."""

# phase number: (accent, pale tint of it, dark shade for lines)
PHASES = {
    1: ("#A8452F", "#F9E4DE", "#6E2D1F"),  # selection
    2: ("#46714F", "#E2F0E1", "#2C4A33"),  # analysis
    3: ("#355C8C", "#E0EAF7", "#223C5C"),  # design
    4: ("#96660F", "#FBEECB", "#61420A"),  # implementation
    5: ("#74447C", "#F1E2F3", "#4B2C51"),  # testing
}

INK = "#221F1C"
ZEBRA = "#F8F6F3"
PASS_TEXT, PASS_FILL = "#1E6B34", "#DCF0DD"
FAIL_TEXT, FAIL_FILL = "#9B1C1C", "#F9DADA"


def word(colour):
    """Word stores colours as blue-green-red integers."""
    value = colour.lstrip("#")
    red, green, blue = (int(value[i:i + 2], 16) for i in (0, 2, 4))
    return red + (green << 8) + (blue << 16)
