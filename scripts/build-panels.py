#!/usr/bin/env python3
"""Regenerates the text panels of the profile README from the data below.

Run from the repo root:  python3 scripts/build-panels.py

It rewrites assets/h-*.svg, proof.svg, how.svg, trajectory.svg and stack.svg. The hero,
the case cards and the project cards are hand-made and stay as they are. Icons come from
scripts/icons.json (Simple Icons and Lucide paths, the same set the portfolio site uses).
Facts follow the CVs and the portfolio at https://saerix.vercel.app/en/dev; update the data
here when they change, then rebuild.
"""
import html
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
ICONS = json.load(open(os.path.join(ROOT, "scripts", "icons.json"), encoding="utf-8"))

SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,'JetBrains Mono','SFMono-Regular',Menlo,Consolas,monospace"
BG, LINE, DARK = "#141417", "#26262B", "#0D0D0F"
ORANGE, TEAL, TEXT, MUTED = "#FF6B35", "#2EC4B6", "#EDEDED", "#8A8A8A"

BRAND = {
    "ts": "#3178C6", "js": "#F7DF1E", "py": "#FFD43B", "react": "#61DAFB", "next": "#E6E6E6",
    "nest": "#E0234E", "fastapi": "#09B39F", "node": "#5FA04E", "pg": "#6F93E6", "prisma": "#8C9BFF",
    "trpc": "#398CCB", "docker": "#2496ED", "n8n": "#EA4B71", "whatsapp": "#25D366", "junit": "#25A162",
    "agents": "#FF5B1F", "cicd": "#2DD4BF", "chatbot": "#FF5B1F", "jest": "#C21325", "tailwind": "#38BDF8",
    "gsap": "#88CE02", "reactquery": "#FF4154", "supabase": "#3ECF8E", "typeorm": "#E83524",
    "vitest": "#8FC13A", "playwright": "#2EAD33", "git": "#F05032", "neovim": "#57A143",
    "linux": "#FCC624",
    "java": "#E76F00", "spring": "#6DB33F", "rabbitmq": "#FF6600", "angular": "#DD0031",
    "kubernetes": "#5B8DEF", "terraform": "#8B6FE8", "aws": "#FF9900", "claude": "#D97757", "pnpm": "#F69220",
}
NAMES = {
    "ts": "TypeScript", "js": "JavaScript", "py": "Python", "react": "React", "next": "Next.js",
    "tailwind": "Tailwind", "reactquery": "React Query", "gsap": "GSAP", "node": "Node.js", "nest": "NestJS",
    "fastapi": "FastAPI", "pg": "PostgreSQL", "prisma": "Prisma", "typeorm": "TypeORM", "trpc": "tRPC",
    "supabase": "Supabase", "agents": "AI agents", "n8n": "n8n", "whatsapp": "WhatsApp API",
    "chatbot": "Chatbots", "jest": "Jest", "vitest": "Vitest", "playwright": "Playwright", "junit": "JUnit",
    "cicd": "CI/CD", "docker": "Docker", "linux": "Linux", "neovim": "Neovim", "git": "Git", "pnpm": "pnpm",
    "claude": "Claude Code", "java": "Java", "spring": "Spring Boot", "rabbitmq": "RabbitMQ",
    "angular": "Angular", "kubernetes": "Kubernetes", "terraform": "Terraform", "aws": "AWS",
}

# ---------------------------------------------------------------- data
HEADINGS = [
    ("h-cases", "01", "Case studies"),
    ("h-meet", "02", "Meetings to memory"),
    ("h-desk", "03", "A desktop that follows the wallpaper"),
    ("h-open", "04", "In the open"),
    ("h-stack", "05", "Stack"),
    ("h-how", "06", "How I work"),
    ("h-path", "07", "Path"),
    ("h-community", "08", "Community and leadership"),
    ("h-contact", "09", "Let's talk"),
]

# Flow of the meetings system: (column label, boxes). A box is (title, text, stack, color).
FLOW = [
    ("CAPTURE", [
        ("Meeting ring", "Floats over any app, records the call and shows a live chat.", "Qt · layer-shell · whisper", ORANGE),
        ("Watch ring", "Watches a video with me: scenes, my comments and hooks.", "Qt · layer-shell · whisper", ORANGE),
    ]),
    ("UNDERSTAND", [
        ("Huginn", "Transcribes, tells who spoke, cuts chapters and summarizes, with every quote checked against the transcript.",
         "whisper.cpp · pyannote · Ollama", TEAL),
    ]),
    ("REMEMBER", [
        ("memoria", "Searches every meeting and note by meaning.", "bge-m3 · SQLite · MCP", ORANGE),
        ("Muninn", "Remembers what I promised and shows one thing at a time.", "Postgres · Redis · Next.js · MCP", ORANGE),
    ]),
]

PROOF = [
    ("4+ years", "shipping web products, from intern to mid-level", ORANGE),
    (">80%", "test coverage on Aeon Tech's product", TEAL),
    ("0 oversold", "200 buyers, 50 units, in stockrush", ORANGE),
    ("72/100", "on the EF SET English test", TEAL),
]

HOW_TITLE = ("Speak", "-driven development.")
HOW_TAGLINE = "I talk, Claude asks, and the spec comes out of the conversation. It is not prompt engineering."
PIPELINE = [
    ("q", "/grill-me", "Grill the plan"),
    ("spec", "/to-spec", "Write the spec"),
    ("tickets", "/to-tickets", "Cut the tickets"),
    ("tdd", "/tdd", "Test first"),
    ("review", "/code-review", "Review in a clean context"),
]
PRINCIPLES = [
    ("Align on the whole", "I ask before I code. The team and the PO share one vision before the first ticket.", ORANGE),
    ("AI executes, I direct", "It researches and executes faster than I do, and flags risks early. It has bias, so the mental model and the questions stay mine.", ORANGE),
    ("Prove it in the open", "Spec, tickets, TDD and review in a public repository, so anyone can check.", TEAL),
    ("Speak up when something is off", "In payments and I see an auth problem elsewhere? I say so, and since code is cheap now, I fix it or write it up right then.", TEAL),
]

PATH_INTRO = ("I like understanding how technology works underneath. It is the closest thing to magic we have: "
              "with a computer and an idea, I can change what is around me.")
PATH = [
    ("School", "Alura", None, "The state of Paraná gave students access to Alura. I started with Java, mostly because of Minecraft."),
    ("2021-22", "UTFPR + TCS", "INTERN", "Computer Engineering in 2021, then Systems Analysis in 2022. First job that June: Java, Spring Boot and Node.js, and Scrum Master on the capstone."),
    ("2023", "TCS", "ANALYST", "Production support for a large retail chain's overnight systems, and the technical link in incident war rooms."),
    ("2024", "Aeon Tech", "JR", "Rebuilt the product with a team of four to five. Front end, auth and the landing page, plus a self-hosted WhatsApp automation base."),
    ("2026", "Aeon Tech + Kaizen", "MID-LEVEL", "Mid-level since March, on Corta-ai across web, API, billing and analytics. Partner-dev at Kaizen, on Atrium."),
]

STACK = [
    ("LANGUAGES", ["ts", "js", "java", "py"]),
    ("FRONT END", ["react", "next", "angular", "tailwind", "reactquery", "gsap"]),
    ("BACK END AND DATA", ["node", "nest", "spring", "fastapi", "pg", "rabbitmq", "prisma", "typeorm", "trpc", "supabase"]),
    ("AUTOMATION AND AI", ["agents", "n8n", "whatsapp", "chatbot"]),
    ("QUALITY AND DELIVERY", ["jest", "vitest", "playwright", "junit", "cicd", "docker", "kubernetes", "terraform", "aws"]),
    ("DAILY TOOLS", ["linux", "neovim", "git", "pnpm", "claude"]),
]


# (period, organization, role, text, color)
COMMUNITY = [
    ("2021-2022", "DACOMP", "President",
     "Computing students' association, UTFPR Corn\u00e9lio Proc\u00f3pio. Named successor by the outgoing president and approved by the association. Sports and community events and the merchandise line.", ORANGE),
    ("2022-2023", "DCE", "President",
     "Central students' union of the same campus, elected in a formal election with a minimum quorum. Student representation on university councils, including COUNI, keeping engagement alive through and after the pandemic.", TEAL),
    ("Since Nov 2026", "Frente Trans de Londrina", "Full-stack developer, volunteer",
     "Building the organization's website, from prototype onwards.", ORANGE),
]


# ---------------------------------------------------------------- helpers
def esc(s):
    return html.escape(s, quote=False)


def wrap(s, size, width, factor=0.54):
    limit = max(1, int(width / (size * factor)))
    lines, cur = [], ""
    for word in s.split():
        trial = (cur + " " + word).strip()
        if len(trial) <= limit or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def t(x, y, s, size, fill, font=SANS, weight=None, spacing=None, anchor=None):
    attrs = f'x="{x}" y="{y}" font-family="{font}" font-size="{size}"'
    if weight:
        attrs += f' font-weight="{weight}"'
    if anchor:
        attrs += f' text-anchor="{anchor}"'
    if spacing:
        attrs += f' letter-spacing="{spacing}"'
    return f'<text {attrs} fill="{fill}">{s}</text>'


def paragraph(x, y, s, size, fill, width, line_h):
    out = []
    for i, line in enumerate(wrap(s, size, width)):
        out.append(t(x, y + i * line_h, esc(line), size, fill))
    return "".join(out), y + len(wrap(s, size, width)) * line_h


def icon(key, x, y, size, color):
    ic = ICONS[key]
    scale = size / 24
    if ic["kind"] == "fill":
        paths = "".join(f'<path d="{d}"/>' for d in ic["paths"])
        return f'<g transform="translate({x},{y}) scale({scale:.4f})" fill="{color}">{paths}</g>'
    return (f'<g transform="translate({x},{y}) scale({scale:.4f})" fill="none" stroke="{color}" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ic["inner"]}</g>')


def write(name, w, h, body, label, rx=20):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">'
           f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{BG}" stroke="{LINE}"/>'
           f'{body}</svg>\n')
    with open(os.path.join(ASSETS, name + ".svg"), "w", encoding="utf-8") as f:
        f.write(svg)


# ---------------------------------------------------------------- panels
def build_headings():
    for name, num, title in HEADINGS:
        line_x = int(68 + len(title) * 15.6 + 24)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 64" role="img" aria-label="{esc(title)}">'
               f'<rect x="0.5" y="0.5" width="1199" height="63" rx="14" fill="{BG}" stroke="{LINE}"/>'
               f'{t(28, 39, num, 14, ORANGE, MONO)}'
               f'{t(68, 42, esc(title), 26, TEXT, MONO, 700)}'
               f'<line x1="{line_x}" y1="32" x2="1172" y2="32" stroke="{LINE}" stroke-width="1"/></svg>\n')
        with open(os.path.join(ASSETS, name + ".svg"), "w", encoding="utf-8") as f:
            f.write(svg)


def build_flow():
    w, bw, xs = 1200, 300, (30, 450, 870)
    heights = {1: 190, 2: 130}
    top, gap = 62, 22
    body, anchors = [], []
    for (label, boxes), x in zip(FLOW, xs):
        body.append(t(x, 34, label, 13, MUTED, MONO, None, 3))
        n = len(boxes)
        bh = heights[2] if n == 2 else heights[1]
        total = 2 * heights[2] + gap
        y0 = top + (total - (n * bh + (n - 1) * gap)) / 2
        col = []
        for i, (title, text_, stack_, color) in enumerate(boxes):
            y = y0 + i * (bh + gap)
            body.append(f'<rect x="{x}" y="{y:.1f}" width="{bw}" height="{bh}" rx="14" fill="{DARK}" stroke="{LINE}"/>')
            body.append(f'<rect x="{x + 16}" y="{y:.1f}" width="{bw - 32}" height="3" rx="1.5" fill="{color}"/>')
            body.append(t(x + 20, f"{y + 38:.1f}", esc(title), 22, TEXT, SANS, 700))
            para, _ = paragraph(x + 20, round(y + 66, 1), text_, 15, MUTED, bw - 40, 20)
            body.append(para)
            body.append(t(x + 20, f"{y + bh - 16:.1f}", esc(stack_), 12, color, MONO))
            col.append(y + bh / 2)
        anchors.append(col)
    for a, b, x_from in ((anchors[0], anchors[1], xs[0] + bw), (anchors[1], anchors[2], xs[1] + bw)):
        x_to = x_from + (xs[1] - xs[0] - bw)
        for ya in a:
            for yb in b:
                body.append(f'<path d="M{x_from + 6} {ya:.1f} C{x_from + 56} {ya:.1f} {x_to - 56} {yb:.1f} {x_to - 8} {yb:.1f}" '
                            f'fill="none" stroke="{LINE}" stroke-width="2"/>')
        for yb in b:
            body.append(f'<polygon points="{x_to - 8},{yb - 5:.1f} {x_to},{yb:.1f} {x_to - 8},{yb + 5:.1f}" fill="{MUTED}"/>')
    h = top + 2 * heights[2] + gap + 28
    write("flow", w, h, "".join(body),
          "The meetings system: two rings capture a call or a video; Huginn transcribes, tells who spoke, cuts chapters and "
          "summarizes; memoria searches everything by meaning and Muninn remembers what I promised.")


def build_proof():
    gap, w, h = 18, 1200, 150
    tile_w = (w - gap * (len(PROOF) - 1)) / len(PROOF)
    body = []
    for i, (value, label, color) in enumerate(PROOF):
        x = i * (tile_w + gap)
        body.append(f'<rect x="{x + 0.5:.1f}" y="0.5" width="{tile_w - 1:.1f}" height="{h - 1}" rx="16" fill="{BG}" stroke="{LINE}"/>')
        body.append(f'<rect x="{x + 16:.1f}" y="0.5" width="{tile_w - 32:.1f}" height="3" rx="1.5" fill="{color}"/>')
        body.append(t(f"{x + 26:.1f}", 70, esc(value), 36, color, MONO, 700))
        for j, line in enumerate(wrap(label, 16, tile_w - 52)):
            body.append(t(f"{x + 26:.1f}", 104 + j * 22, esc(line), 16, MUTED))
    label = "Proof: " + "; ".join(f"{v} {l}" for v, l, _ in PROOF)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">{"".join(body)}</svg>\n'
    with open(os.path.join(ASSETS, "proof.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


def build_proof_mobile():
    """Narrow 2x2 variant of proof.svg: same tiles, 600 px wide, so the text stays readable on a phone."""
    gap, w, tile_h = 14, 600, 150
    tile_w = (w - gap) / 2
    body = []
    for i, (value, label, color) in enumerate(PROOF):
        x = (i % 2) * (tile_w + gap)
        y = (i // 2) * (tile_h + gap)
        body.append(f'<rect x="{x + 0.5:.1f}" y="{y + 0.5}" width="{tile_w - 1:.1f}" height="{tile_h - 1}" rx="16" fill="{BG}" stroke="{LINE}"/>')
        body.append(f'<rect x="{x + 16:.1f}" y="{y + 0.5}" width="{tile_w - 32:.1f}" height="3" rx="1.5" fill="{color}"/>')
        body.append(t(f"{x + 22:.1f}", y + 68, esc(value), 34, color, MONO, 700))
        for j, line in enumerate(wrap(label, 18, tile_w - 44)):
            body.append(t(f"{x + 22:.1f}", y + 104 + j * 24, esc(line), 18, MUTED))
    h = 2 * tile_h + gap
    label = "Proof: " + "; ".join(f"{v} {l}" for v, l, _ in PROOF)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">{"".join(body)}</svg>\n'
    with open(os.path.join(ASSETS, "proof-m.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


def waveform(x0, cy, count=26, bar=6, gap=4):
    out = []
    for i in range(count):
        base = 14 + (math.sin(i * 1.7) + math.sin(i * 0.63 + 1) + 2) * 13
        lo = max(4, base * 0.3)
        color = TEAL if i % 7 == 0 else ORANGE
        x = x0 + i * (bar + gap)
        delay = -((i * 137) % 1150) / 1000
        out.append(
            f'<rect x="{x}" y="{cy - base / 2:.1f}" width="{bar}" height="{base:.1f}" rx="3" fill="{color}" fill-opacity="{0.5 + base / 100:.2f}">'
            f'<animate attributeName="height" values="{lo:.1f};{base:.1f};{lo:.1f}" dur="1.15s" begin="{delay}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{cy - lo / 2:.1f};{cy - base / 2:.1f};{cy - lo / 2:.1f}" dur="1.15s" begin="{delay}s" repeatCount="indefinite"/>'
            f'</rect>'
        )
    return "".join(out)


def build_how():
    w, m = 1200, 44
    body = []
    # title and tagline on the left, mic and waveform on the right
    body.append(t(m, 70, f'<tspan fill="{ORANGE}">{HOW_TITLE[0]}</tspan>{esc(HOW_TITLE[1])}', 36, TEXT, SANS, 800))
    tag, _ = paragraph(m, 108, HOW_TAGLINE, 18, MUTED, 620, 26)
    body.append(tag)
    mic_x, mic_y = 790, 70
    body.append(f'<circle cx="{mic_x}" cy="{mic_y}" r="30" fill="{ORANGE}"/>')
    body.append(f'<circle cx="{mic_x}" cy="{mic_y}" r="30" fill="none" stroke="{ORANGE}" stroke-opacity="0.5">'
                f'<animate attributeName="r" values="30;46;30" dur="2.4s" repeatCount="indefinite"/>'
                f'<animate attributeName="stroke-opacity" values="0.5;0;0.5" dur="2.4s" repeatCount="indefinite"/></circle>')
    body.append(icon("mic", mic_x - 14, mic_y - 14, 28, "#0D0D0F"))
    body.append(waveform(mic_x + 62, mic_y))
    body.append(t(mic_x + 62, mic_y + 52, "I TALK", 12, ORANGE, MONO, None, 2))

    # pipeline
    py = 205
    body.append(t(m, py - 30, "THEN THE SAME FIVE STEPS, EVERY TIME", 12, MUTED, MONO, None, 2))
    span = w - 2 * m
    centers = [m + span * (i + 0.5) / len(PIPELINE) for i in range(len(PIPELINE))]
    body.append(f'<line x1="{centers[0]:.1f}" y1="{py + 22}" x2="{centers[-1]:.1f}" y2="{py + 22}" stroke="{LINE}" stroke-width="2"/>')
    for i, (key, skill, title) in enumerate(PIPELINE):
        cx = centers[i]
        a, b = i / len(PIPELINE), (i + 1) / len(PIPELINE)
        times = f"0;{a:.3f};{min(a + 0.03, b):.3f};{max(b - 0.03, a):.3f};{b:.3f};1"
        body.append(f'<circle cx="{cx:.1f}" cy="{py + 22}" r="34" fill="{ORANGE}" opacity="0">'
                    f'<animate attributeName="opacity" values="0;0;0.16;0.16;0;0" keyTimes="{times}" dur="10s" repeatCount="indefinite"/></circle>')
        body.append(f'<circle cx="{cx:.1f}" cy="{py + 22}" r="22" fill="{DARK}" stroke="{ORANGE}" stroke-width="2"/>')
        body.append(icon(key, f"{cx - 10:.1f}", py + 12, 20, ORANGE))
        body.append(t(f"{cx:.1f}", py + 72, esc(skill), 14, TEXT, MONO, 700, None, "middle"))
        for j, line in enumerate(wrap(title, 15, 190)):
            body.append(t(f"{cx:.1f}", py + 94 + j * 19, esc(line), 15, MUTED, SANS, None, None, "middle"))

    # principles
    top = py + 160
    body.append(f'<line x1="{m}" y1="{top}" x2="{w - m}" y2="{top}" stroke="{LINE}" stroke-width="1"/>')
    col_w = span / len(PRINCIPLES)
    end = top
    for i, (title, text_, color) in enumerate(PRINCIPLES):
        x = m + i * col_w
        body.append(t(f"{x:.1f}", top + 38, f"0{i + 1}", 13, color, MONO, None, 2))
        ty = top + 66
        for line in wrap(title, 20, col_w - 24, 0.52):
            body.append(t(f"{x:.1f}", ty, esc(line), 20, TEXT, SANS, 700))
            ty += 26
        para, ty = paragraph(f"{x:.1f}", ty + 6, text_, 16, MUTED, col_w - 28, 23)
        body.append(para)
        end = max(end, ty)
    write("how", w, end + 30, "".join(body),
          "How I work, speak-driven development: I talk, Claude asks, and the spec comes out of the conversation. "
          "Grill the plan, write the spec, cut the tickets, test first, review in a clean context.")


def build_path():
    w, pitch, text_w = 1272, 240, 212
    body = ['<g transform="translate(36,36)">']
    intro, y = paragraph(0, 30, PATH_INTRO, 20, TEXT, 1180, 30)
    body.append(intro)
    line_y = y + 24
    body.append(f'<line x1="0" y1="{line_y}" x2="1200" y2="{line_y}" stroke="{LINE}" stroke-width="2"/>')
    end = line_y
    for i, (year, org, level, text_) in enumerate(PATH):
        x = i * pitch
        now = i == len(PATH) - 1
        color = TEAL if now else ORANGE
        body.append(f'<circle cx="{x + 8}" cy="{line_y}" r="8" fill="{DARK}" stroke="{color}" stroke-width="3"/>')
        if now:
            body.append(f'<circle cx="{x + 8}" cy="{line_y}" r="8" fill="none" stroke="{TEAL}">'
                        f'<animate attributeName="r" values="8;18;8" dur="2.4s" repeatCount="indefinite"/>'
                        f'<animate attributeName="stroke-opacity" values="0.6;0;0.6" dur="2.4s" repeatCount="indefinite"/></circle>')
        ty = line_y + 42
        body.append(t(x, ty, year, 14, color, MONO, None, 2))
        ty += 32
        for line in wrap(org, 21, text_w, 0.5):
            body.append(t(x, ty, esc(line), 21, TEXT, SANS, 700))
            ty += 26
        if level:
            body.append(t(x, ty + 2, level, 12, color, MONO, None, 2))
            ty += 24
        else:
            ty += 4
        para, ty = paragraph(x, ty + 2, text_, 16, MUTED, text_w, 22)
        body.append(para)
        end = max(end, ty)
    body.append("</g>")
    write("trajectory", w, end + 36 + 28, "".join(body),
          "Path: school with Alura and Java, 2022 intern at TCS, 2023 analyst at TCS, 2024 junior at Aeon Tech, "
          "2026 mid-level at Aeon Tech and partner developer at Kaizen.")


def build_community():
    w, gap, h_pad = 1200, 18, 28
    card_w = (w - gap * (len(COMMUNITY) - 1)) / len(COMMUNITY)
    cards, height = [], 0
    for i, (period, org, role, text_, color) in enumerate(COMMUNITY):
        x = i * (card_w + gap)
        inner = [t(f"{x + 24:.1f}", 42, esc(period.upper()), 12, color, MONO, None, 2)]
        y = 76
        for line in wrap(org, 22, card_w - 48, 0.52):
            inner.append(t(f"{x + 24:.1f}", y, esc(line), 22, TEXT, SANS, 700))
            y += 28
        inner.append(t(f"{x + 24:.1f}", y, esc(role), 15, color, SANS, 700))
        para, end = paragraph(f"{x + 24:.1f}", y + 32, text_, 16, MUTED, card_w - 48, 23)
        inner.append(para)
        height = max(height, end + h_pad)
        cards.append((x, color, "".join(inner)))
    body = []
    for x, color, inner in cards:
        body.append(f'<rect x="{x + 0.5:.1f}" y="0.5" width="{card_w - 1:.1f}" height="{height - 1}" rx="16" fill="{BG}" stroke="{LINE}"/>')
        body.append(f'<rect x="{x + 16:.1f}" y="0.5" width="{card_w - 32:.1f}" height="3" rx="1.5" fill="{color}"/>')
        body.append(inner)
    label = "Community and leadership: " + " ".join(f"{r}, {o}, {p}. {x}" for p, o, r, x, _ in COMMUNITY)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {height}" role="img" aria-label="{esc(label)}">{"".join(body)}</svg>\n'
    with open(os.path.join(ASSETS, "community.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


def build_stack():
    w, tile, pitch, label_w = 1272, 52, 86, 250
    body = ['<g transform="translate(36,32)">']
    y = 0
    for row_label, keys in STACK:
        body.append(t(0, y + 33, esc(row_label), 13, MUTED, MONO, None, 1.5))
        for i, key in enumerate(keys):
            x = label_w + i * pitch
            color = BRAND[key]
            body.append(f'<rect x="{x}" y="{y + 4}" width="{tile}" height="{tile}" rx="12" fill="{color}" fill-opacity="0.09" '
                        f'stroke="{color}" stroke-opacity="0.35"/>')
            body.append(icon(key, x + 13, y + 17, 26, color))
            body.append(t(x + tile / 2, y + tile + 22, esc(NAMES[key]), 12, MUTED, SANS, None, None, "middle"))
        y += 92
        body.append(f'<line x1="0" y1="{y - 12}" x2="1200" y2="{y - 12}" stroke="{LINE}" stroke-width="1"/>')
    body.append("</g>")
    write("stack", w, y + 32 + 20, "".join(body), "Tech stack: " + "; ".join(f"{r.lower()}: " + ", ".join(NAMES[k] for k in ks) for r, ks in STACK))


# ---------------------------------------------------------------- phone variants (600 px wide, bigger type)
# GitHub has no responsive CSS, so the README uses <picture> with a max-width media query to pick these files.
MW = 600


def svg_m(name, h, body, label, frame=True):
    frame_el = f'<rect x="0.5" y="0.5" width="{MW - 1}" height="{h - 1}" rx="18" fill="{BG}" stroke="{LINE}"/>' if frame else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {MW} {h}" role="img" aria-label="{esc(label)}">'
           f'{frame_el}{body}</svg>\n')
    with open(os.path.join(ASSETS, name + "-m.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


def build_headings_mobile():
    for name, num, title in HEADINGS:
        line_x = int(60 + len(title) * 13.2 + 18)
        body = (f'{t(20, 34, num, 13, ORANGE, MONO)}{t(56, 36, esc(title), 22, TEXT, MONO, 700)}')
        if line_x < MW - 24:
            body += f'<line x1="{line_x}" y1="28" x2="{MW - 20}" y2="28" stroke="{LINE}" stroke-width="1"/>'
        svg_m(name, 52, body, title)


def build_flow_mobile():
    body, y = [], 20
    bw, x = MW - 40, 20
    groups = FLOW
    for gi, (label, boxes) in enumerate(groups):
        body.append(t(x, y + 12, label, 13, MUTED, MONO, None, 3))
        y += 28
        for title, text_, stack_, color in boxes:
            lines = wrap(text_, 17, bw - 40)
            bh = 40 + 8 + len(lines) * 23 + 14 + 24
            body.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="14" fill="{DARK}" stroke="{LINE}"/>')
            body.append(f'<rect x="{x + 16}" y="{y}" width="{bw - 32}" height="3" rx="1.5" fill="{color}"/>')
            body.append(t(x + 20, y + 36, esc(title), 24, TEXT, SANS, 700))
            for i, line in enumerate(lines):
                body.append(t(x + 20, y + 68 + i * 23, esc(line), 17, MUTED))
            body.append(t(x + 20, y + bh - 16, esc(stack_), 13, color, MONO))
            y += bh + 12
        if gi < len(groups) - 1:
            cx = MW / 2
            body.append(f'<polygon points="{cx - 9},{y + 2} {cx + 9},{y + 2} {cx},{y + 15}" fill="{MUTED}"/>')
            y += 30
    svg_m("flow", y + 8, "".join(body), "The meetings system: two rings capture a call or a video; Huginn transcribes, tells who spoke, cuts chapters and "
          "summarizes; memoria searches everything by meaning and Muninn remembers what I promised.", frame=False)


def build_how_mobile():
    m = 24
    body = []
    body.append(t(m, 64, f'<tspan fill="{ORANGE}">{HOW_TITLE[0]}</tspan>{esc(HOW_TITLE[1])}', 32, TEXT, SANS, 800))
    tag, y = paragraph(m, 100, HOW_TAGLINE, 18, MUTED, MW - 2 * m, 26)
    body.append(tag)
    my = y + 34
    body.append(f'<circle cx="{m + 26}" cy="{my}" r="26" fill="{ORANGE}"/>')
    body.append(f'<circle cx="{m + 26}" cy="{my}" r="26" fill="none" stroke="{ORANGE}" stroke-opacity="0.5">'
                f'<animate attributeName="r" values="26;40;26" dur="2.4s" repeatCount="indefinite"/>'
                f'<animate attributeName="stroke-opacity" values="0.5;0;0.5" dur="2.4s" repeatCount="indefinite"/></circle>')
    body.append(icon("mic", m + 12, my - 14, 28, "#0D0D0F"))
    body.append(t(m + 70, my + 6, "I TALK", 14, ORANGE, MONO, None, 2))
    y = my + 60
    body.append(t(m, y, "THEN THE SAME FIVE STEPS, EVERY TIME", 13, MUTED, MONO, None, 1))
    y += 18
    body.append(f'<line x1="{m + 22}" y1="{y + 22}" x2="{m + 22}" y2="{y + 22 + 62 * (len(PIPELINE) - 1)}" stroke="{LINE}" stroke-width="2"/>')
    for key, skill, title in PIPELINE:
        cy = y + 22
        body.append(f'<circle cx="{m + 22}" cy="{cy}" r="22" fill="{DARK}" stroke="{ORANGE}" stroke-width="2"/>')
        body.append(icon(key, m + 12, cy - 10, 20, ORANGE))
        body.append(t(m + 60, cy - 2, esc(skill), 17, TEXT, MONO, 700))
        body.append(t(m + 60, cy + 20, esc(title), 16, MUTED))
        y += 62
    y += 24
    body.append(f'<line x1="{m}" y1="{y}" x2="{MW - m}" y2="{y}" stroke="{LINE}" stroke-width="1"/>')
    y += 8
    for i, (title, text_, color) in enumerate(PRINCIPLES):
        body.append(t(m, y + 34, f"0{i + 1}", 13, color, MONO, None, 2))
        ty = y + 62
        for line in wrap(title, 22, MW - 2 * m, 0.52):
            body.append(t(m, ty, esc(line), 22, TEXT, SANS, 700))
            ty += 28
        para, ty = paragraph(m, ty + 4, text_, 17, MUTED, MW - 2 * m, 24)
        body.append(para)
        y = ty + 16
    svg_m("how", y + 8, "".join(body),
          "How I work, speak-driven development: I talk, Claude asks, and the spec comes out of the conversation. "
          "Grill the plan, write the spec, cut the tickets, test first, review in a clean context.")


def build_path_mobile():
    m, tx = 24, 56
    body = []
    intro, y = paragraph(m, 40, PATH_INTRO, 18, TEXT, MW - 2 * m, 27)
    body.append(intro)
    top = y + 20
    entries, y = [], top
    for i, (year, org, level, text_) in enumerate(PATH):
        now = i == len(PATH) - 1
        color = TEAL if now else ORANGE
        e = [f'<circle cx="{m + 8}" cy="{y + 6}" r="8" fill="{DARK}" stroke="{color}" stroke-width="3"/>',
             t(tx, y + 12, year, 15, color, MONO, None, 2)]
        ty = y + 42
        for line in wrap(org, 22, MW - tx - m, 0.5):
            e.append(t(tx, ty, esc(line), 22, TEXT, SANS, 700))
            ty += 28
        if level:
            e.append(t(tx, ty, level, 13, color, MONO, None, 2))
            ty += 24
        para, ty = paragraph(tx, ty + 2, text_, 16, MUTED, MW - tx - m, 23)
        e.append(para)
        entries.append("".join(e))
        y = ty + 22
    body.append(f'<line x1="{m + 8}" y1="{top + 6}" x2="{m + 8}" y2="{y - 30}" stroke="{LINE}" stroke-width="2"/>')
    body.extend(entries)
    svg_m("trajectory", y + 8, "".join(body),
          "Path: school with Alura and Java, 2022 intern at TCS, 2023 analyst at TCS, 2024 junior at Aeon Tech, "
          "2026 mid-level at Aeon Tech and partner developer at Kaizen.")


def build_stack_mobile():
    m, tile, pitch, per = 24, 60, 110, 5
    body, y = [], 24
    for row_label, keys in STACK:
        body.append(t(m, y + 12, esc(row_label), 13, MUTED, MONO, None, 1.5))
        y += 28
        for r in range(0, len(keys), per):
            for i, key in enumerate(keys[r:r + per]):
                x = m + i * pitch
                color = BRAND[key]
                body.append(f'<rect x="{x}" y="{y}" width="{tile}" height="{tile}" rx="14" fill="{color}" fill-opacity="0.09" stroke="{color}" stroke-opacity="0.35"/>')
                body.append(icon(key, x + 15, y + 15, 30, color))
                body.append(t(x + tile / 2, y + tile + 20, esc(NAMES[key]), 14, MUTED, SANS, None, None, "middle"))
            y += tile + 38
        body.append(f'<line x1="{m}" y1="{y - 4}" x2="{MW - m}" y2="{y - 4}" stroke="{LINE}" stroke-width="1"/>')
        y += 22
    svg_m("stack", y, "".join(body), "Tech stack: " + "; ".join(f"{r.lower()}: " + ", ".join(NAMES[k] for k in ks) for r, ks in STACK))


def build_community_mobile():
    gap, body, y = 14, [], 0
    for period, org, role, text_, color in COMMUNITY:
        inner = [t(24, y + 40, esc(period.upper()), 13, color, MONO, None, 2)]
        ty = y + 74
        for line in wrap(org, 24, MW - 48, 0.52):
            inner.append(t(24, ty, esc(line), 24, TEXT, SANS, 700))
            ty += 30
        for line in wrap(role, 17, MW - 48, 0.52):
            inner.append(t(24, ty, esc(line), 17, color, SANS, 700))
            ty += 23
        para, ty = paragraph(24, ty + 10, text_, 16, MUTED, MW - 48, 23)
        inner.append(para)
        h = ty + 24 - y
        body.append(f'<rect x="0.5" y="{y + 0.5}" width="{MW - 1}" height="{h - 1}" rx="16" fill="{BG}" stroke="{LINE}"/>')
        body.append(f'<rect x="16" y="{y + 0.5}" width="{MW - 32}" height="3" rx="1.5" fill="{color}"/>')
        body.append("".join(inner))
        y += h + gap
    svg_m("community", y - gap, "".join(body),
          "Community and leadership: " + " ".join(f"{r}, {o}, {p}. {x}" for p, o, r, x, _ in COMMUNITY), frame=False)


if __name__ == "__main__":
    build_headings()
    build_proof()
    build_proof_mobile()
    build_flow()
    build_how()
    build_path()
    build_stack()
    build_community()
    build_headings_mobile()
    build_flow_mobile()
    build_how_mobile()
    build_path_mobile()
    build_stack_mobile()
    build_community_mobile()
    print("built:", ", ".join(n for n, *_ in HEADINGS), "proof, flow, how, trajectory, stack")
