#!/usr/bin/env python3
"""Chart helpers for Market Insights posts (used by the monthly Dubai data report).

Post bodies may not contain <script> or <style>, so every chart here is plain HTML
with inline styles: it renders crisply, stays readable on phones and needs no files.

Usage (from the repo root):
    import sys; sys.path.insert(0, "_tools"); import charts as C
    html = C.kpis([("Sales value", "AED 31.2bn", "+4.1% vs Oct"), ...])
    html += C.columns("Monthly sales value (AED bn)", ["Jul", "Aug", ...], [28.1, 29.4, ...],
                      fmt=lambda v: f"{v:.1f}", source="Dubai Land Department transaction data")

Every function returns a <figure> (or <div>) string to paste into _content/<slug>.html.
All numbers must come from the data file; the helpers never invent or round silently
beyond the fmt you pass.
"""
import html as _h

MAROON = "#8b1e1e"
GOLD = "#c5a059"
NAVY = "#0a1329"
MUTED = "#55606f"
LINE = "#e7dfd0"
CREAM = "#faf6f0"
TRACK = "#f1ebe0"
PALETTE = [MAROON, GOLD, NAVY, "#7d8a99", "#b9a27a", "#c9b9b9"]

e = lambda s: _h.escape(str(s), quote=True)

_FIG = ("margin:1.6rem 0;padding:1.1rem 1.1rem .9rem;border:1px solid " + LINE +
        ";border-radius:6px;background:#fff")
_TITLE = "margin:0 0 .9rem;font-weight:700;font-size:1rem;line-height:1.3;color:" + NAVY
_CAP = "margin:.8rem 0 0;font-size:.78rem;color:" + MUTED


def _fig(title, inner, source=None, note=None):
    cap = ""
    bits = []
    if note:
        bits.append(e(note))
    if source:
        bits.append("Source: " + e(source))
    if bits:
        cap = f'<figcaption style="{_CAP}">{" ".join(bits)}</figcaption>'
    return (f'<figure style="{_FIG}"><div style="{_TITLE}">{e(title)}</div>{inner}{cap}</figure>\n')


def _num(v, fmt):
    return fmt(v) if fmt else f"{v:,}"


def kpis(items):
    """Row of headline figures. items: list of (label, value_text, change_text_or_None).
    Change text starting with '+' is shown in green-ish ink, '-' in maroon, else muted."""
    cells = []
    for label, value, change in items:
        col = MUTED
        if change and change.strip().startswith("+"):
            col = "#1f6b3a"
        elif change and change.strip().startswith(("-", "−")):
            col = MAROON
        ch = f'<div style="font-size:.8rem;color:{col};margin-top:.15rem;white-space:nowrap">{e(change)}</div>' if change else ""
        cells.append(
            f'<div style="padding:.8rem .9rem;background:{CREAM};border:1px solid {LINE};border-radius:6px">'
            f'<div style="font-size:.78rem;color:{MUTED}">{e(label)}</div>'
            f'<div style="font-size:1.35rem;font-weight:700;color:{NAVY};line-height:1.2;white-space:nowrap">{e(value)}</div>{ch}</div>')
    return ('<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:.6rem;margin:1.2rem 0">'
            + "".join(cells) + "</div>\n")


def columns(title, labels, values, fmt=None, highlight=-1, height=200, source=None, note=None):
    """Vertical columns over time (e.g. monthly sales value). The highlighted column
    (default: last) is maroon, the rest gold. Value labels show on every column when
    there are 8 or fewer, otherwise only on the highlighted and the highest column."""
    n = len(values)
    vmax = max(values) or 1
    hi = highlight % n
    top = max(range(n), key=lambda i: values[i])
    show_all = n <= 8
    cols = []
    for i, (lab, v) in enumerate(zip(labels, values)):
        pct = max(2.0, 100.0 * v / vmax)
        col = MAROON if i == hi else GOLD
        lbl = _num(v, fmt) if (show_all or i in (hi, top)) else ""
        cols.append(
            f'<div style="flex:1 1 0;min-width:0;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%">'
            f'<div style="position:relative;width:72%;max-width:44px;height:{pct:.1f}%;background:{col};border-radius:3px 3px 0 0">'
            f'<div style="position:absolute;bottom:100%;left:50%;transform:translateX(-50%);padding-bottom:.2rem;font-size:.72rem;font-weight:600;color:{NAVY if i == hi else MUTED};white-space:nowrap">{e(lbl)}</div></div></div>')
    labs = "".join(
        f'<div style="flex:1 1 0;min-width:0;text-align:center;font-size:.72rem;color:{MUTED};overflow:hidden;white-space:nowrap">{e(l)}</div>'
        for l in labels)
    inner = (f'<div style="display:flex;gap:4px;align-items:flex-end;height:{height}px;border-bottom:1px solid {LINE};padding-top:1.1rem">{"".join(cols)}</div>'
             f'<div style="display:flex;gap:4px;margin-top:.35rem">{labs}</div>')
    return _fig(title, inner, source, note)


def hbars(title, labels, values, fmt=None, highlight=None, source=None, note=None, colour=MAROON):
    """Horizontal bars, best for ranked categories (top areas, property types).
    highlight: optional index drawn in navy."""
    vmax = max(values) or 1
    rows = []
    for i, (lab, v) in enumerate(zip(labels, values)):
        pct = max(1.0, 100.0 * v / vmax)
        col = NAVY if (highlight is not None and i == highlight) else colour
        rows.append(
            f'<div style="display:grid;grid-template-columns:minmax(0,9.5em) minmax(0,1fr) auto;gap:.6rem;align-items:center;margin:.3rem 0">'
            f'<div style="font-size:.85rem;color:{NAVY};line-height:1.25">{e(lab)}</div>'
            f'<div style="background:{TRACK};border-radius:3px;height:14px"><div style="width:{pct:.1f}%;height:100%;background:{col};border-radius:3px"></div></div>'
            f'<div style="font-size:.85rem;font-weight:600;color:{NAVY};white-space:nowrap;text-align:right">{e(_num(v, fmt))}</div></div>')
    return _fig(title, "".join(rows), source, note)


def split(title, parts, fmt=None, source=None, note=None):
    """One 100% bar showing shares (e.g. off-plan vs ready, apartments vs villas).
    parts: list of (label, value). Shares are computed from the values given."""
    tot = sum(v for _, v in parts) or 1
    segs, keys = [], []
    for i, (lab, v) in enumerate(parts):
        col = PALETTE[i % len(PALETTE)]
        share = 100.0 * v / tot
        txt = f"{share:.0f}%" if share >= 9 else ""
        segs.append(f'<div style="width:{share:.2f}%;background:{col};color:#fff;font-size:.78rem;font-weight:700;display:flex;align-items:center;justify-content:center;white-space:nowrap;overflow:hidden">{txt}</div>')
        keys.append(f'<div style="display:flex;align-items:center;gap:.4rem;font-size:.82rem;color:{NAVY}"><span style="width:11px;height:11px;border-radius:2px;background:{col};flex:none"></span>'
                    f'<span>{e(lab)}: <b>{e(_num(v, fmt))}</b> ({share:.1f}%)</span></div>')
    inner = (f'<div style="display:flex;height:30px;border-radius:4px;overflow:hidden">{"".join(segs)}</div>'
             f'<div style="display:flex;flex-wrap:wrap;gap:.4rem 1.1rem;margin-top:.7rem">{"".join(keys)}</div>')
    return _fig(title, inner, source, note)


def compare(title, labels, current, previous, cur_name, prev_name, fmt=None, source=None, note=None):
    """Two thin bars per category: this period vs a comparison period (e.g. Nov vs Oct,
    or Nov 2027 vs Nov 2026)."""
    vmax = max(max(current), max(previous)) or 1
    rows = []
    for lab, c, p in zip(labels, current, previous):
        rows.append(
            f'<div style="display:grid;grid-template-columns:minmax(0,9.5em) minmax(0,1fr) auto;gap:.2rem .6rem;align-items:center;margin:.45rem 0">'
            f'<div style="grid-row:span 2;font-size:.85rem;color:{NAVY};line-height:1.25">{e(lab)}</div>'
            f'<div style="background:{TRACK};border-radius:3px;height:11px"><div style="width:{max(1, 100 * c / vmax):.1f}%;height:100%;background:{MAROON};border-radius:3px"></div></div>'
            f'<div style="font-size:.8rem;font-weight:600;color:{NAVY};white-space:nowrap;text-align:right">{e(_num(c, fmt))}</div>'
            f'<div style="background:{TRACK};border-radius:3px;height:11px"><div style="width:{max(1, 100 * p / vmax):.1f}%;height:100%;background:{GOLD};border-radius:3px"></div></div>'
            f'<div style="font-size:.8rem;color:{MUTED};white-space:nowrap;text-align:right">{e(_num(p, fmt))}</div></div>')
    key = (f'<div style="display:flex;gap:1.1rem;font-size:.8rem;color:{NAVY};margin-bottom:.4rem">'
           f'<span><span style="display:inline-block;width:11px;height:11px;background:{MAROON};border-radius:2px;vertical-align:-1px"></span> {e(cur_name)}</span>'
           f'<span><span style="display:inline-block;width:11px;height:11px;background:{GOLD};border-radius:2px;vertical-align:-1px"></span> {e(prev_name)}</span></div>')
    return _fig(title, key + "".join(rows), source, note)


def table(title, header, rows, source=None, note=None, numeric_from=1):
    """Data table in a horizontal scroller. Columns from numeric_from onwards are right-aligned."""
    th = "".join(f'<th style="text-align:{"right" if i >= numeric_from else "left"};padding:.45rem .5rem;border-bottom:2px solid {LINE};font-size:.8rem;color:{MUTED};white-space:nowrap">{e(h)}</th>'
                 for i, h in enumerate(header))
    body = ""
    for r in rows:
        body += "<tr>" + "".join(
            f'<td style="text-align:{"right" if i >= numeric_from else "left"};padding:.45rem .5rem;border-bottom:1px solid {LINE};{"white-space:nowrap;font-variant-numeric:tabular-nums" if i >= numeric_from else ""}">{e(c)}</td>'
            for i, c in enumerate(r)) + "</tr>"
    inner = f'<div class="tscroll"><table style="margin:0"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'
    return _fig(title, inner, source, note)
