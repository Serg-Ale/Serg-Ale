#!/usr/bin/env python3
"""Builds assets/case-*-m.svg, the 600 px phone variants of the hand-made case cards.

It reads the text out of assets/case-*.svg (kicker, title, subtitle, status, three columns, chips)
and lays it out in one column with bigger type. Edit the wide card, then rerun this script.
Run from the repo root:  python3 scripts/build-cases-mobile.py
"""
import html
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,'JetBrains Mono','SFMono-Regular',Menlo,Consolas,monospace"
BG, LINE, DARK, TEXT, MUTED = "#141417", "#26262B", "#0D0D0F", "#EDEDED", "#8A8A8A"
W, M = 600, 24
CARDS = ["case-corta", "case-kaizen", "case-aeon", "case-stockrush"]


def esc(s):
    return html.escape(s, quote=False)


def wrap(s, size, width, factor=0.48):
    limit = max(1, int(width / (size * factor)))
    lines, cur = [], ""
    for word in s.split():
        trial = (cur + " " + word).strip()
        if len(trial) <= limit or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + ([cur] if cur else [])


def join_lines(parts):
    out = ""
    for p in parts:
        out += p if out.endswith("-") else (" " + p if out else p)
    return out


def attr(a, k):
    m = re.search(rf'\b{k}="([^"]*)"', a)
    return m.group(1) if m else None


def parse(name):
    s = open(os.path.join(ASSETS, name + ".svg"), encoding="utf-8").read()
    label = html.unescape(attr(s[:600], "aria-label") or name)
    items = []
    for m in re.finditer(r"<text([^>]*)>(.*?)</text>", s, re.S):
        a = m.group(1)
        items.append(dict(x=float(attr(a, "x")), y=float(attr(a, "y")), size=float(attr(a, "font-size")),
                          fill=attr(a, "fill"), text=html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()))
    return label, items


def build(name):
    label, items = parse(name)
    kicker = next(i for i in items if i["size"] == 13 and i["x"] < 100)
    title = next(i for i in items if i["size"] == 36)
    sub = next(i for i in items if i["size"] == 17)
    status = next(i for i in items if i["size"] == 13 and i["x"] > 600)
    heads = sorted((i for i in items if i["size"] == 12), key=lambda i: i["x"])
    chips = [i["text"] for i in items if i["size"] == 14]
    body, y = [], 36
    body.append(f'<text x="{M}" y="{y}" font-family="{MONO}" font-size="13" letter-spacing="2" fill="{kicker["fill"]}">{esc(kicker["text"])}</text>')
    sw = len(status["text"]) * 9 + 28
    body.append(f'<rect x="{W - M - sw}" y="{y - 20}" width="{sw}" height="30" rx="15" fill="none" stroke="{status["fill"]}"/>')
    body.append(f'<text x="{W - M - sw / 2}" y="{y}" text-anchor="middle" font-family="{MONO}" font-size="13" letter-spacing="1" fill="{status["fill"]}">{esc(status["text"])}</text>')
    y += 52
    body.append(f'<text x="{M}" y="{y}" font-family="{SANS}" font-size="38" font-weight="800" fill="{TEXT}">{esc(title["text"])}</text>')
    y += 14
    for line in wrap(sub["text"], 18, W - 2 * M):
        y += 25
        body.append(f'<text x="{M}" y="{y}" font-family="{SANS}" font-size="18" fill="{MUTED}">{esc(line)}</text>')
    y += 22
    for h in heads:
        lines = [i for i in items if i["size"] == 18 and abs(i["x"] - h["x"]) < 1]
        color = lines[0]["fill"]
        body.append(f'<line x1="{M}" y1="{y}" x2="{W - M}" y2="{y}" stroke="{LINE}"/>')
        y += 30
        body.append(f'<rect x="{M}" y="{y - 14}" width="22" height="3" rx="1.5" fill="{h["fill"]}"/>')
        y += 14
        body.append(f'<text x="{M}" y="{y}" font-family="{MONO}" font-size="13" letter-spacing="2" fill="{h["fill"]}">{esc(h["text"])}</text>')
        for line in wrap(join_lines([l["text"] for l in sorted(lines, key=lambda i: i["y"])]), 18, W - 2 * M):
            y += 27
            body.append(f'<text x="{M}" y="{y}" font-family="{SANS}" font-size="18" fill="{color}">{esc(line)}</text>')
        y += 24
    body.append(f'<line x1="{M}" y1="{y}" x2="{W - M}" y2="{y}" stroke="{LINE}"/>')
    y += 22
    x = M
    for c in chips:
        cw = len(c) * 8.6 + 28
        if x + cw > W - M:
            x, y = M, y + 40
        body.append(f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="30" rx="15" fill="{BG}" stroke="{LINE}"/>')
        body.append(f'<text x="{x + cw / 2:.1f}" y="{y + 20}" text-anchor="middle" font-family="{SANS}" font-size="15" fill="{TEXT}">{esc(c)}</text>')
        x += cw + 8
    h = y + 30 + 24
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" role="img" aria-label="{esc(label)}">'
           f'<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="18" fill="{BG}" stroke="{LINE}"/>{"".join(body)}</svg>\n')
    open(os.path.join(ASSETS, name + "-m.svg"), "w", encoding="utf-8").write(svg)
    return h


if __name__ == "__main__":
    print({n: build(n) for n in CARDS})
