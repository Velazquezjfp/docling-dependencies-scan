"""SVG figures for the reports. Stdlib only.

The surface is fixed white so a figure reads the same in any viewer and in print.
One blue hue is used throughout: every figure shows a single series.
"""
from html import escape

SURFACE, INK, INK_SOFT, GRID, AXIS = "#ffffff", "#191919", "#666666", "#e7e7e7", "#c2c2c2"
SERIES = "#257de0"
BLOCK_FILLS = ("#cce3fd", "#b6d5f8", "#9dc8f7")  # light steps of the same blue
FONT = "system-ui, -apple-system, 'Segoe UI', sans-serif"


def _svg(width, height, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}" role="img" aria-label="{escape(label)}" '
            f'font-family="{FONT}">\n<rect width="{width}" height="{height}" fill="{SURFACE}"/>\n'
            f'{body}</svg>\n')


def _text(x, y, content, size=12, fill=INK, anchor="start", weight="400"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{escape(str(content))}</text>\n')


def compact(number):
    for limit, suffix in ((1e6, "M"), (1e3, "K")):
        if number >= limit:
            return f"{number / limit:.1f}{suffix}"
    return str(number)


def layout(index_bytes, data_bytes, file_bytes):
    """Schematic of a safetensors file: three parts that add up to the file size."""
    parts = [("Length field", 8, "says how long the index is", 150),
             ("Index", index_bytes, "JSON text: name, type, shape, position", 250),
             ("Numbers", data_bytes, "the arrays, back to back", 314)]
    width, body, x = 720, "", 0
    for (name, size, note, box), fill in zip(parts, BLOCK_FILLS):
        body += f'<rect x="{x}" y="0" width="{box - 2}" height="72" rx="4" fill="{fill}"/>\n'
        body += _text(x + 12, 24, name, 13, weight="600")
        body += _text(x + 12, 44, f"{size:,} bytes", 13)
        body += _text(x + 12, 62, note, 11, INK_SOFT)
        x += box
    leftover = file_bytes - 8 - index_bytes - data_bytes
    body += _text(0, 98, f"8 + {index_bytes:,} + {data_bytes:,} = {8 + index_bytes + data_bytes:,} bytes", 13)
    body += _text(0, 118, f"File size {file_bytes:,} bytes. Unexplained bytes: {leftover}.", 13, weight="600")
    body += _text(width, 118, "Boxes not to scale", 11, INK_SOFT, "end")
    return _svg(width, 128, body, "Byte layout of the file")


def ranked_bars(rows, unit):
    """Horizontal bars, largest first. rows: list of (label, value)."""
    rows = sorted(rows, key=lambda row: row[1], reverse=True)
    label_width, bar_area, pitch, top = 230, 400, 26, 6
    width, height = 720, top + pitch * len(rows) + 22
    peak = max(value for _, value in rows)
    body = f'<line x1="{label_width}" y1="{top}" x2="{label_width}" y2="{height - 22}" stroke="{AXIS}"/>\n'
    for row, (label, value) in enumerate(rows):
        y = top + pitch * row + 5
        length = max(bar_area * value / peak, 1)
        body += _text(label_width - 10, y + 12, label, 12, INK, "end")
        body += (f'<path d="M{label_width},{y} h{max(length - 4, 0):.1f} a4,4 0 0 1 4,4 v6 a4,4 0 0 1 -4,4 '
                 f'h-{max(length - 4, 0):.1f} z" fill="{SERIES}"/>\n')
        body += _text(label_width + length + 8, y + 12, compact(value), 12, INK)
    body += _text(label_width, height - 4, unit, 11, INK_SOFT)
    return _svg(width, height, body, f"Size of each component, {unit}")


def distribution(hist, lo, hi, total, show=0.5):
    """Share of all numbers per 0.01-wide bin, for values between -show and +show."""
    step = (hi - lo) / len(hist)
    first, last = round((-show - lo) / step), round((show - lo) / step)
    shares = [100 * count / total for count in hist[first:last]]
    left, top, plot_w, plot_h = 52, 28, 640, 200
    width, height = left + plot_w + 28, top + plot_h + 44
    ceiling = 5 * (int(max(shares) // 5) + 1)
    body = ""
    for tick in range(0, ceiling + 1, 5):
        y = top + plot_h - plot_h * tick / ceiling
        body += f'<line x1="{left}" y1="{y:.1f}" x2="{left + plot_w}" y2="{y:.1f}" stroke="{AXIS if tick == 0 else GRID}"/>\n'
        body += _text(left - 8, y + 4, f"{tick}%", 11, INK_SOFT, "end")
    points = [(left + plot_w * (i + 0.5) / len(shares), top + plot_h - plot_h * share / ceiling)
              for i, share in enumerate(shares)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    base = top + plot_h
    body += f'<polygon points="{left},{base} {line} {left + plot_w},{base}" fill="{SERIES}" fill-opacity="0.10"/>\n'
    body += f'<polyline points="{line}" fill="none" stroke="{SERIES}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>\n'
    for i in range(5):
        value = -show + i * show / 2
        x = left + plot_w * i / 4
        body += _text(x, base + 18, f"{value:+.2f}".replace("+0.00", "0"), 11, INK_SOFT, "middle")
    body += _text(left + plot_w / 2, base + 38, "Value of the number", 11, INK_SOFT, "middle")
    body += _text(left, 12, "Share of all numbers per 0.01 step", 11, INK_SOFT)
    return _svg(width, height, body, "Distribution of the stored numbers")


def filters(values, shape, per_row=16):
    """Draw each first-layer filter (k x k x 3 numbers) as a k x k colour tile: the
    three input channels become red, green and blue; mid-grey means zero."""
    count, channels, rows, cols = shape
    cell = max(42 // rows, 4)
    tile, gap = cell * cols, 6
    lines = -(-count // per_row)
    width, height = per_row * (tile + gap) - gap, lines * (cell * rows + gap) - gap
    body, size = "", channels * rows * cols
    for index in range(count):
        block = values[index * size:(index + 1) * size]
        scale = max(abs(v) for v in block) or 1.0
        x0, y0 = (index % per_row) * (tile + gap), (index // per_row) * (cell * rows + gap)
        for r in range(rows):
            for c in range(cols):
                rgb = [round(127.5 + 127.5 * block[ch * rows * cols + r * cols + c] / scale) for ch in range(3)]
                body += (f'<rect x="{x0 + c * cell}" y="{y0 + r * cell}" width="{cell}" height="{cell}" '
                         f'fill="#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"/>\n')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
            f'height="{height}" role="img" aria-label="First-layer filters drawn as colour tiles" '
            f'shape-rendering="crispEdges">\n{body}</svg>\n')
