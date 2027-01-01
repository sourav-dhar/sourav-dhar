#!/usr/bin/env python3
"""Draws every graphic on this profile, in a wide and a phone version, into art/.

    python3 scripts/draw.py            fetch live numbers (needs GITHUB_TOKEN), then draw
    python3 scripts/draw.py --offline  draw from the numbers saved last time

Standard library only. Fonts, logos, the portrait grid and saved numbers live in scripts/assets.
README.md is written by hand; this script never touches it.
"""
import json, math, os, re, sys, urllib.request
from collections import deque
from datetime import date, datetime, timezone
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
A, OUT = HERE / "assets", HERE.parent / "art"
USER, ORG = "sourav-dhar", "dahara-ai-labs"
LAB, SGL = "theschoolofai/era-v5-lab", ("sgl-project", "sglang", 53755)
WIDE, SLIM = 1200, 600


def load(name):
    return json.loads((A / name).read_text())


FONTS, WIDTHS, ICONS = load("fonts.json"), load("widths.json"), load("icons.json")
PAPER, DEEP, RULE, INK, SOFT, TEAL, VIOLET, MINT = "#ECEFE8", "#E1E6DD", "#C6CEC4", "#17283A", "#4A5A68", "#2F6F6A", "#6A4FA3", "#8FC1B9"
PALE = "#D3DCE2"
CELLS = ["#DCE3D8", "#B4D2CB", "#7FB3AA", "#468680", "#1F5450"]

# ---------- words ----------
PROJECTS = [
    ("Avikala", ORG + "/avikala", "Reads PDFs and scans on your own computer, and says what it could not read.", [("6", "ways to run it")]),
    ("moe-lab", ORG + "/moe-lab", "Turns a dense model into a mixture of experts, then checks whether that was worth it.", [("7", "conversions tried"), ("0", "beat the dense one")]),
    ("Bharat Data Atlas", ORG + "/bharat-data-atlas", "A measured data recipe and tokenizer for Indian-language models.", [("1.66", "tokens per word"), ("2.60", "for Gemma 4")]),
    ("Attention Variants Lab", ORG + "/attention-variants-lab", "Attention from 2017 to today, written from scratch in PyTorch and tested.", [("21", "token mixers"), ("11", "positional schemes")]),
    ("nanoserve", ORG + "/nanoserve", "A small LLM engine: paged KV cache, continuous batching, a Triton decode kernel.", [("2", "model families served")]),
    ("LedgerLens MCP", USER + "/ledgerlens-mcp", "A fintech MCP server on AWS, with synthetic banking data and OAuth 2.1.", [("72", "bank procedures searched")]),
]
NEWS = 5  # the first five projects each get a "newest change" row
LIVE = [
    ("Training loop, interrogated", "A 10.8M-parameter GPT that reports on itself, with a planted bug to find."),
    ("Optimizer claims, re-measured", "Six claims, 408 training runs. Type in gradients and watch Adam step."),
    ("ZeRO on 32 GPUs", "Distributed training on 32 virtual GPUs built from threads, every byte counted."),
    ("Run it backwards", "A 20M-parameter GPT that rebuilds its activations instead of storing them."),
    ("One becomes many", "One dense model, cut into experts seven ways. Every chart comes from the logs."),
    ("LedgerLens, explained", "How a fintech MCP server on AWS is designed, secured and run."),
]
CODE = '''class SouravDhar(nn.Module):
    """LLM engineer in Bangalore, India."""

    def __init__(self):
        super().__init__()
        self.lab = "Dahara AI Labs, co-founder"
        self.building = "ERA V5, a mixture of experts"
        self.before = ["TerraPay", "India Post"]
        self.experts = nn.ModuleList([
            Data(), MoE(), FineTuning(),
            Quantization(), Serving(),
        ])

    def forward(self, idea):
        for expert in self.experts:
            idea = expert(idea)
        return measure(idea)  # publish what failed too'''
CODE_PHONE = '''class SouravDhar(nn.Module):
  """LLM engineer in Bangalore."""

  def __init__(self):
    super().__init__()
    self.lab = "Dahara AI Labs, co-founder"
    self.building = "ERA V5"
    self.before = ["TerraPay",
                   "India Post"]
    self.experts = nn.ModuleList([
      Data(), MoE(), FineTuning(),
      Quantization(), Serving(),
    ])

  def forward(self, idea):
    for expert in self.experts:
      idea = expert(idea)
    # publish what failed too
    return measure(idea)'''
MODEL = [("Data", "English, code and Indian languages"), ("Tokenizer", "Built on the Brahmic tokenizer, for nine Indian scripts"),
         ("Kronecker embeddings", "Each token's vector comes from its own bytes"), ("20 layers", "Three Gated DeltaNet, one sparse attention, five times over"),
         ("KAS head", "Scores the next token from its bytes")]
IDEAS = [("mHC", "Four streams run through the layers, mixed for every token."), ("DroPE", "Switches the position signal off late in training. Not run yet."),
         ("Growth", "1.1B, 10.8B, 26.7B, then 99B. Each stage starts from the last.")]
ERA = [("Data pipeline", "Turned 1.44M documents into 1.13B tokens"), ("Data mixture", "22 small experiments to choose the mix"),
       ("Quantization", "25% lower KL divergence, experts-only 4-bit"), ("KV cache", "1.94× the capacity with FP8 in vLLM"),
       ("Fine-tuning", "38% less memory for LoRA on Qwen3-8B"),
       ("Inference", "2.34× faster with speculative decoding")]
CAREER = [("2026 to now", "ERA V5 and Dahara AI Labs", "Training data, quantization, reinforcement learning and serving for open models."),
          ("2024 to 2026", "TerraPay", "Support agents that automated 60% of tickets, search for 8 departments, and fraud ranking with 35% fewer false positives."),
          ("2015 to 2024", "India Post and its Payments Bank", "Credit scorecards and customer targeting models."),
          ("Studied", "NIT Agartala, then UT Austin", "Mechanical engineering, then a postgraduate program in AI and ML.")]
NOTES = [("A dense model beat all seven of my mixture-of-experts conversions.", "moe-lab"),
         ("Reversible training matched standard loss with 23% less memory, at 0.79× speed.", "Run it backwards"),
         ("FP8 did nothing for narrow experts. At DeepSeek-V3 width it was up to 1.32× faster.", "ERA V5, #1015"),
         ("A standard English web filter keeps 86% of English pages and under 9% of Indic ones.", "Bharat Data Atlas"),
         ("Deletion Tuning on Qwen3-8B went from out of memory to 62 GB on one A100.", "ERA V5, post-training"),
         ("Keeping only the experts at 4-bit cut KL divergence by a quarter.", "ERA V5, #963"),
         ("Speculative decoding made Llama-3.1-8B generate 2.34× faster.", "ERA V5, #934")]
STACK = [("Train", ["python:Python", "pytorch:PyTorch", "huggingface:Hugging Face", "jupyter:Jupyter", "kaggle:Kaggle", "modal:Modal"]),
         ("Serve", ["vllm:vLLM", ":SGLang", "fastapi:FastAPI", "docker:Docker", "kubernetes:Kubernetes", "redis:Redis"]),
         ("Build", ["langchain:LangChain", "langgraph:LangGraph", "postgresql:PostgreSQL", "neo4j:Neo4j", "amazonwebservices:AWS", "githubactions:Actions"])]
EXPERTS = ["Data", "Tokenizers", "Attention", "MoE routing", "Post-training", "Quantization", "KV cache", "Serving"]
SAYS = [("pretraining data for Indic languages", (0, 1)), ("mixture-of-experts architecture", (3, 2)), ("reinforcement learning with GRPO", (4, 0)),
        ("quantized models that keep their answers", (5, 6)), ("fast and faithful LLM serving", (7, 6))]
FLOW = [("A page", "drawn from the PDF or scan"), ("Layout", "PP-DocLayoutV3 finds every part"), ("Reading", "PaddleOCR-VL reads each part"),
        ("Assembly", "put back in reading order"), ("Result", "Markdown, JSON and Excel, gaps marked")]
LOOP = [("Schedule", "who is ready"), ("Build batch", "all of them"), ("Forward", "one pass"), ("Sample", "next tokens"), ("Stream", "free memory")]


# ---------- numbers ----------
def query():
    repos = ""
    for i, (_, slug, *_) in enumerate(PROJECTS):
        o, r = slug.split("/")
        prs = "pullRequests(states:MERGED,first:40,orderBy:{field:UPDATED_AT,direction:DESC}){nodes{title mergedAt author{login}}}" if i < NEWS else ""
        repos += f'p{i}:repository(owner:"{o}",name:"{r}"){{languages(first:12){{edges{{size node{{name}}}}}}{prs}}}'
    return ('{user(login:"%s"){contributionsCollection{totalCommitContributions totalPullRequestContributions totalPullRequestReviewContributions '
            "totalIssueContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}}"
            'lab:search(query:"repo:%s author:%s is:pr is:merged",type:ISSUE){issueCount}'
            'sgl:repository(owner:"%s",name:"%s"){pullRequest(number:%d){state}}%s}' % (USER, LAB, USER, *SGL, repos))


def newest(nodes):
    """My newest merged change in a project, skipping housekeeping."""
    mine = sorted((p for p in nodes if (p["author"] or {}).get("login") == USER), key=lambda p: p["mergedAt"], reverse=True)
    for p in mine:
        m = re.match(r"^(\w+)(\([^)]*\))?!?: (.+)", p["title"])
        if m and m[1].lower() not in ("feat", "fix", "exp", "perf"):
            continue
        t = "".join(c for c in (m[3] if m else p["title"]).replace("`", "") if c in WIDTHS["sans"])
        t = re.sub(r"(\s*\([^()]*\))+$", "", t) or t  # drop trailing notes such as "(Refs #7)"
        return [t[0].upper() + t[1:], p["mergedAt"][:10]]
    return None


def numbers(offline):
    f = A / "numbers.json"
    old = json.loads(f.read_text()) if f.exists() else {}
    if offline:
        return old
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query()}).encode(),
                                 {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile-art"})
    reply = json.loads(urllib.request.urlopen(req, timeout=30).read())
    if reply.get("errors"):
        sys.exit(f"GitHub returned an error, nothing was redrawn: {reply['errors']}")
    d = reply["data"]
    c, langs = d["user"]["contributionsCollection"], {}
    for i in range(len(PROJECTS)):
        for e in d[f"p{i}"]["languages"]["edges"]:
            if e["node"]["name"] not in ("Jupyter Notebook", "HTML", "CSS"):
                langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    was = old.get("news", [None] * NEWS)
    new = {"day": datetime.now(timezone.utc).date().isoformat(),
           "lab": max(d["lab"]["issueCount"], old.get("lab", 0)),  # search can briefly under-count
           "total": c["contributionCalendar"]["totalContributions"], "sgl": d["sgl"]["pullRequest"]["state"],
           "split": [["Commits", c["totalCommitContributions"]], ["Pull requests", c["totalPullRequestContributions"]],
                     ["Issues", c["totalIssueContributions"]], ["Reviews", c["totalPullRequestReviewContributions"]]],
           "weeks": [[[x["date"], x["weekday"], x["contributionCount"]] for x in w["contributionDays"]] for w in c["contributionCalendar"]["weeks"]],
           "langs": sorted(langs.items(), key=lambda x: -x[1]),
           "news": [newest(d[f"p{i}"]["pullRequests"]["nodes"]) or was[i] for i in range(NEWS)]}
    f.write_text(json.dumps(new, separators=(",", ":")))
    return new


# ---------- drawing helpers ----------
def T(x, y, s, size, font="sans", fill=INK, anchor=""):
    a = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x:g}" y="{y:g}" class="{font}" font-size="{size:g}" fill="{fill}"{a}>{escape(str(s))}</text>'


def width(s, size, font="sans"):
    return sum(WIDTHS[font].get(c, .6) for c in str(s)) * size + (str(s).count(" ") * .12 * size if font == "display" else 0)


def wrap(s, size, room, font="sans"):
    lines = [""]
    for word in s.split():
        t = (lines[-1] + " " + word).strip()
        if width(t, size, font) > room and lines[-1]:
            lines.append(word)
        else:
            lines[-1] = t
    return lines


def para(x, y, s, size, room, lead, font="sans", fill=SOFT, anchor=""):
    ls = wrap(s, size, room, font)
    return "".join(T(x, y + i * lead, t, size, font, fill, anchor) for i, t in enumerate(ls)), y + (len(ls) - 1) * lead


def cut(s, size, room, font="sans"):
    if width(s, size, font) <= room:
        return s
    while width(s + "...", size, font) > room:
        s = s[:-1]
    return s.rstrip(" ,.:;") + "..."


FAMILY = {"display": ("SD Display", 600, "Didot,'Bodoni 72',Georgia,serif"), "sans": ("SD Sans", 400, "Helvetica,Arial,sans-serif"),
          "sansb": ("SD Sans", 600, "Helvetica,Arial,sans-serif"), "mono": ("SD Mono", 400, "Menlo,Consolas,monospace"),
          "monob": ("SD Mono", 700, "Menlo,Consolas,monospace")}


def sheet(w, h, title, body, css="", bg=PAPER):
    faces = "".join(f"@font-face{{font-family:'{n}';font-weight:{wt};src:url(data:font/woff2;base64,{FONTS[k]}) format('woff2')}}"
                    f".{k}{{font-family:'{n}',{fb};font-weight:{wt}{';word-spacing:.12em' if k == 'display' else ''}}}"
                    for k, (n, wt, fb) in FAMILY.items() if f'class="{k}"' in body)
    t = escape(title, quote=True)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h:g}" width="{w}" height="{h:g}" role="img" aria-label="{t}"><title>{t}</title>'
            f"<style>{faces}{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.move{{display:none}}}}</style>"
            f'<rect width="{w}" height="{h:g}" fill="{bg}"/>{body}</svg>\n')


WAVE_CSS = ".wv{animation:wv 26s linear infinite}@keyframes wv{to{transform:translateX(-400px)}}"
PULSE = ".pu{animation:pu 2.4s ease-in-out infinite}@keyframes pu{50%{opacity:.35}}"
STEP_CSS = ".st{animation:st 7.5s linear infinite backwards}@keyframes st{0%{opacity:0}3%,17%{opacity:.75}21%,100%{opacity:0}}"


def wave(w):
    out = ""
    for k in range(7):
        ph = k * 2 * math.pi / 7
        pts = (f"{x} {17 + 8.5 * math.sin(math.pi * x / 100 + ph * .45) * math.cos(math.pi * x / 200 + ph):.1f}" for x in range(0, w + 409, 8))
        out += f'<path d="M{"L".join(pts)}" fill="none" stroke="{TEAL}" stroke-width=".9" opacity=".75"/>'
    return f'<g class="wv">{out}</g>'


def head(m, title, sub):
    """Wave, heading and one line under it. Returns the drawing and the y where content can start."""
    if not m:
        return wave(WIDE) + T(64, 100, title, 52, "display") + T(64, 142, sub, 21, "sans", SOFT), 190
    b, y = para(36, 88, title, 41, 528, 46, "display", INK)
    c, y = para(36, y + 38, sub, 21, 528, 29)
    return wave(SLIM) + b + c, y + 44


def shade(h, f):
    return "#" + "".join(f"{max(0, min(255, round(int(h[i:i + 2], 16) * f))):02x}" for i in (1, 3, 5))


def contrast(a, b):
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4 for v in c]
        return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)


def levels(days):
    v = sorted(c for *_, c in days if c)
    q = [v[int(len(v) * f)] for f in (.25, .5, .75)] if v else [1, 2, 3]
    return lambda c: 0 if not c else 1 + sum(c > k for k in q)


K = WIDE / 880  # the hero, skyline and snake are drawn on an 880 (phone: 440) grid


# ---------- sections: each takes the numbers and whether this is the phone version ----------
def hero(n, m):
    step = 3.8
    loop, win, lx = step * len(SAYS), 100 / len(SAYS), 27 if m else 47
    up = 14 if m else 0
    b = (T(lx - 1, 88 - up, "What I work on", 50, "display") + T(lx, 130 - up, "LLM engineer", 25, "sansb", TEAL)
         + T(lx, 170 - up, "Pretraining data, fine-tuning and RL,", 17, "sans", SOFT) + T(lx, 194 - up, "quantization and inference.", 17, "sans", SOFT)
         + T(lx, 228 - up, "Co-founder of Dahara AI Labs, Bangalore", 15, "sans", SOFT))
    b += f'<g transform="translate({-412 if m else 0} {214 if m else 0})">'
    rx, ry, cw, ch = 494, 128, 128, 38
    pos = [(576 + (i % 2) * 140, 32 + (i // 2) * 52) for i in range(8)]
    lines = []
    for x, y in pos:
        ey = y + ch / 2
        if x > 600:  # reach the second column through the gap under the first
            g = y + ch + 7
            lines.append(f"M{rx + 22} {ry}C542 {ry} 534 {g} 570 {g}H{x - 22}C{x - 10} {g} {x - 14} {ey:g} {x} {ey:g}")
        else:
            lines.append(f"M{rx + 22} {ry}C546 {ry} 534 {ey:g} {x} {ey:g}")
    b += "".join(f'<path d="{p}" fill="none" stroke="{RULE}" stroke-width="1.4"/>' for p in lines)
    b += f'<path d="M420 {ry}H{rx - 22}" stroke="{RULE}" stroke-width="1.4"/>'
    for i, (x, y) in enumerate(pos):
        b += f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="8" fill="{PAPER}" stroke="{RULE}"/>' + T(x + 64, y + 24.5, EXPERTS[i], 15, "sans", SOFT, "middle")
    for k, (_, pick) in enumerate(SAYS):
        g = f'<path d="M420 {ry}H{rx - 22}" stroke="{TEAL}" stroke-width="2"/>'
        for i in pick:
            x, y = pos[i]
            g += (f'<path d="{lines[i]}" fill="none" stroke="{TEAL}" stroke-width="2"/><rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="8" fill="{TEAL}"/>'
                  + T(x + 64, y + 24.5, EXPERTS[i], 15, "sansb", PAPER, "middle"))
        b += f'<g class="on{"" if k else " first"}" style="animation-delay:{k * step:g}s">{g}</g>'
        for i in pick:
            b += (f'<circle class="move" r="4.5" fill="{VIOLET}" opacity="0"><animateMotion path="M420 {ry}H{rx}L{lines[i][1:]}" dur="{loop:g}s" begin="{k * step:g}s" '
                  f'repeatCount="indefinite" calcMode="linear" keyPoints="0;1;1" keyTimes="0;{.62 / loop:.4f};1"/><animate attributeName="opacity" values="1;1;0;0" '
                  f'keyTimes="0;{.6 / loop:.4f};{.64 / loop:.4f};1" dur="{loop:g}s" begin="{k * step:g}s" repeatCount="indefinite"/></circle>')
    b += (f'<circle cx="{rx}" cy="{ry}" r="22" fill="{PAPER}" stroke="{VIOLET}" stroke-width="2"/>'
          f'<path d="M{rx - 9} {ry}H{rx - 1}L{rx + 8} {ry - 8}M{rx - 1} {ry}L{rx + 8} {ry + 8}" stroke="{VIOLET}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
          + T(rx, ry + 42, "router", 14, "sans", SOFT, "middle") + "</g>")
    size, x0, y0 = (19, lx, 492) if m else (26, lx, 304)
    if not m:
        b += f'<path d="M47 264H833" stroke="{RULE}"/>'
    css = (f".on{{opacity:0;animation:on {loop:g}s linear infinite backwards}}.first{{opacity:1}}@keyframes on{{0%{{opacity:0}}.3%{{opacity:1}}"
           f"{win - 1:.2f}%{{opacity:1}}{win - .2:.2f}%{{opacity:0}}100%{{opacity:0}}}}")
    for k, (say, _) in enumerate(SAYS):
        w = width(say, size, "display") + 2
        b += (f'<g class="on{"" if k else " first"}" style="animation-delay:{k * step:g}s">' + T(x0, y0, say, size, "display")
              + f'<g class="t{k}"><rect x="{x0}" y="{y0 - 24}" width="{w + 14:.0f}" height="34" fill="{PAPER}"/><rect x="{x0 + 2}" y="{y0 - 19}" width="3" height="25" fill="{TEAL}"/></g></g>')
        css += (f".t{k}{{transform:translateX({w:.0f}px);animation:t{k} {loop:g}s infinite backwards;animation-delay:{k * step:g}s}}@keyframes t{k}{{0%,{.5 / loop * 100:.2f}%"
                f"{{transform:none;animation-timing-function:linear}}{1.9 / loop * 100:.2f}%,100%{{transform:translateX({w:.0f}px)}}}}")
    return sheet(SLIM if m else WIDE, 730 if m else 460, "Sourav Dhar, LLM engineer. A router picks two skills at a time and writes what I work on: "
                 + "; ".join(s for s, _ in SAYS) + ".", f'<g transform="scale({K:.4f})">{b}</g>', css)


LILAC = "#BBA6EC"
SYNTAX = re.compile(r'(?P<str>""".*?"""|"[^"]*")|(?P<note>#.*)|(?P<key>\b(?:class|def|for|in|return)\b)|(?P<self>\bself\b)|(?P<call>\b[A-Za-z_]+(?=\())')


def highlight(line):
    out, at = "", 0
    for m in SYNTAX.finditer(line):
        fill, bold = {"str": (MINT, 0), "note": ("#93A5B2", 0), "key": (LILAC, 1), "self": (LILAC, 0), "call": (PAPER, 1)}[m.lastgroup]
        out += escape(line[at:m.start()]) + f'<tspan fill="{fill}"{" font-weight=" + chr(34) + "700" + chr(34) if bold else ""}>{escape(m[0])}</tspan>'
        at = m.end()
    return out + escape(line[at:])


def face(x, y, side, loop):
    """The portrait as points of light that start as noise and settle into a face, like a diffusion model."""
    grid = load("portrait.json")
    p, clouds, seed = side / len(grid), [{} for _ in range(40)], 7
    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            if v < 0:
                continue
            seed = (seed * 1103515245 + 12345) % 2 ** 31
            tone = max(0, min(1, (v - 70) / 155))
            s = round(max(.16, tone ** 1.5 * .57) * p * 5) / 5
            clouds[(seed >> 16) % 40].setdefault((s, tone < .5), []).append(f"M{x + (c + r % 2 / 2) * p:.1f} {y + r * p:.1f}h0")
    out, css = "", ""
    for k, cloud in enumerate(clouds):
        a, far = k * 2.399963, 70 + (k * 53) % 110  # golden angle: spreads the clouds evenly
        dots = "".join(f'<path stroke="{MINT if low else PAPER}" stroke-width="{2 * s:.1f}" d="{"".join(d)}"/>' for (s, low), d in sorted(cloud.items()))
        out += f'<g class="d{k}">{dots}</g>'
        off = f"{{transform:translate({far * math.cos(a):.0f}px,{far * math.sin(a):.0f}px);opacity:.3}}"
        lag = k % 8 * .8
        css += (f".d{k}{{animation:d{k} {loop}s cubic-bezier(.3,0,.15,1) infinite}}@keyframes d{k}{{0%,{2 + lag:.1f}%{off}{20 + lag:.1f}%,{86 + lag:.1f}%{{transform:none;opacity:1}}100%{off}}}")
    return f'<g stroke-linecap="round" fill="none">{out}</g>', css


def about(n, m):
    b, y = head(m, "Who I am", "From data and AI in payments and banking to building the models themselves.")
    lines = (CODE_PHONE if m else CODE).split("\n")
    size, lead, side = (20.5, 31, 400) if m else (17, 26.5, 430)
    loop, bar = 14, 44
    x0, w = (0, SLIM) if m else (64, 1072)
    fx, fy = (SLIM - side) / 2 if m else x0 + 14, y + bar + (0 if m else 14)
    art, css = face(fx, fy, side, loop)
    cx, cy = (36, fy + side + 78) if m else (x0 + 484, y + bar + 48)
    h = (cy + len(lines) * lead + 6 if m else y + bar + 508) - y
    clip = f'<clipPath id="pane"><rect x="{x0}" y="{y + bar}" width="{w if m else 458}" height="{side + 40 if m else h - bar:.0f}"/></clipPath>'
    b += f'<rect x="{x0}" y="{y}" width="{w}" height="{h:.0f}" fill="{INK}"/><rect x="{x0}" y="{y}" width="{w}" height="{bar}" fill="#21364B"/>'
    b += f'<rect x="{x0}" y="{y}" width="138" height="{bar}" fill="{INK}"/><rect x="{x0}" y="{y}" width="138" height="3" fill="{MINT}"/>' + T(x0 + 22, y + 29, "sourav.py", 16.5, "mono", PAPER)
    if not m:
        b += f'<path d="M{x0 + 458} {y + bar}V{y + h:.0f}" stroke="#2C4257"/>'
    body = [i for i, s in enumerate(lines) if s.strip()]
    b += f'<rect class="ln move" x="{cx - 14}" y="{cy - lead * .7:.1f}" width="{x0 + w - cx + 2}" height="{lead}" fill="#21364B"/>{clip}<g clip-path="url(#pane)">{art}</g>'
    b += T(fx + side / 2, fy + side + (28 if m else 34), "me = denoise(noise)", 17 if m else 15.5, "mono", "#93A5B2", "middle")
    for i, s in enumerate(lines):
        if s.strip():
            pad = len(s) - len(s.lstrip())
            b += f'<text class="mono" x="{cx + pad * size * .6:.1f}" y="{cy + i * lead:.1f}" font-size="{size}" fill="{PALE}">{highlight(s.strip())}</text>'
    each = 100 / len(body)
    css += (f".ln{{animation:ln {len(body) * .9:.1f}s step-end infinite}}@keyframes ln{{"
            + "".join(f"{k * each:.2f}%{{transform:translateY({i * lead:.1f}px)}}" for k, i in enumerate(body)) + "}.mono,.monob{white-space:pre}")
    return sheet(SLIM if m else WIDE, y + h + (0 if m else 34), "Who I am, written as a Python class: LLM engineer in Bangalore, co-founder of Dahara AI Labs, building ERA V5. Before: TerraPay and India Post. "
                 "Experts: data, mixture of experts, GRPO, quantization, serving. Beside it, my portrait forms out of random dots.", b, WAVE_CSS + css)


def model(n, m):
    """The ERA V5 model, from text to next token. The design is the teams' work; era() shows mine."""
    b, y = head(m, "The model we are building", "In ERA V5, 12 teams are building the successor to LightningLM in the open. The main training run is still ahead.")
    title = ("The model being built in ERA V5, the successor to LightningLM. Planned at about 99B parameters. " + " ".join(f"{k}: {v}." for k, v in MODEL)
             + " 384 experts, eight for each token. " + " ".join(f"{k}: {v}" for k, v in IDEAS))
    dark = "#2B4256"

    def box(x, y, w, h, c, extra=""):
        return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="2" fill="{c}"{extra}/>'

    def glyph(i, x, y):  # each about 120 tall
        if i == 0:
            return "".join(box(x + (k * 23) % 31, y + k * 17, 60 + (k * 37) % 50, 7, PALE if k % 3 else MINT) for k in range(7))
        if i == 1:
            return "".join(box(x + a, y + 8 + q * 30, w, 20, LILAC if (q + j) % 3 == 0 else MINT) for q, row in enumerate(
                (((0, 44), (50, 24), (80, 44)), ((0, 22), (28, 60), (94, 30)), ((0, 52), (58, 38), (102, 22)), ((0, 30), (36, 34), (76, 48)))) for j, (a, w) in enumerate(row))
        if i in (2, 4):
            return "".join(box(x + c * 11, y + 6 + q * 14, 9, 11, MINT if (c * 7 + q * 5 + i * 3 + c * q) % 6 == 0 else dark) for q in range(8) for c in range(14 if i == 2 else 9))
        bars = "".join(box(x + k * 13, y, 9, 120, LILAC if k % 4 == 3 else MINT, f' class="ly" style="animation-delay:{k * .16:.2f}s"') for k in range(20))
        return bars + "".join(f'<path d="M{x - 5} {y + 24 + k * 24}H{x + 261}" stroke="{PAPER}" stroke-width="1.8"/>' for k in range(4))

    def experts(x, y, cols, step):
        dots, lit = "", ""
        for k in range(384):
            dots += f'<circle cx="{x + (k % cols) * step:.1f}" cy="{y + k // cols * step:.1f}" r="3.2"/>'
        for s in range(4):  # four picks of eight, one after another
            picks = [(s * 97 + j * 47 + j * j * 5) % 384 for j in range(8)]
            lit += f'<g class="ex{"" if s else " first"}" style="animation-delay:{s * 1.5:g}s" fill="{MINT}">' + "".join(
                f'<circle cx="{x + (k % cols) * step:.1f}" cy="{y + k // cols * step:.1f}" r="4.6"/>' for k in picks) + "</g>"
        return f'<g fill="{dark}">{dots}</g>{lit}'

    css = (WAVE_CSS + ".ly{animation:ly 5s linear infinite}@keyframes ly{0%,16%,100%{opacity:1}6%{opacity:.35}}"
           ".ex{opacity:0;animation:ex 6s linear infinite backwards}.first{opacity:1}@keyframes ex{0%{opacity:0}2%,23%{opacity:1}25%,100%{opacity:0}}")
    if m:
        p, yy = "", y + 44
        for i, (k, v) in enumerate(MODEL):
            if i == 3:
                p += T(36, yy + 6, k, 26, "display", PAPER)
                t, y2 = para(36, yy + 38, v, 20, 528, 27, "sans", PALE)
                p += t + f'<g transform="translate(46 {y2 + 24}) scale(1.94 1)">{glyph(3, 0, 0)}</g>'
                p += T(36, y2 + 190, "384 experts, eight for each token", 26, "display", PAPER) + experts(42, y2 + 218, 32, 16.6)
                yy = y2 + 218 + 12 * 16.6 + 44
            else:
                p += glyph(i, 36, yy - 12) + T(214, yy + 14, k, 26, "display", PAPER)
                p += para(214, yy + 46, v, 20, 350, 27, "sans", PALE)[0]
                yy += 162
        p += f'<path d="M36 {yy - 28}H564" stroke="{SOFT}"/>'
        yy += 16
        for k, v in IDEAS:
            t, y2 = para(36, yy + 32, v, 20, 528, 27, "sans", PALE)
            p += T(36, yy, k, 24, "sansb", MINT) + t
            yy = y2 + 52
        return sheet(SLIM, yy + 4, title, b + f'<rect y="{y}" width="600" height="{yy - y - 22:g}" fill="{INK}"/>' + p, css)
    xs, rooms = (104, 288, 482, 706, 1000), (158, 172, 200, 260, 122)
    p = ""
    for i, (k, v) in enumerate(MODEL):
        p += glyph(i, xs[i], 232)
        kk = wrap(k, 20, rooms[i], "sansb")
        p += "".join(T(xs[i], 390 + j * 24, t, 20, "sansb", PAPER) for j, t in enumerate(kk))
        p += para(xs[i], 390 + len(kk) * 24 + 2, v, 18, rooms[i], 24, "sans", PALE)[0]
    p += f'<path d="M104 536H1096" stroke="{SOFT}"/>' + T(104, 580, "384 experts, eight for each token", 26, "display", PAPER) + T(1096, 580, "planned size, about 99B parameters", 18, "sans", PALE, "end")
    p += experts(108, 610, 64, 15.6) + f'<path d="M104 716H1096" stroke="{SOFT}"/>'
    for i, (k, v) in enumerate(IDEAS):
        p += T(104 + i * 344, 758, k, 20, "sansb", MINT) + para(104 + i * 344, 786, v, 18, 304, 24, "sans", PALE)[0]
    return sheet(WIDE, 880, title, b + f'<rect x="64" y="190" width="1072" height="654" fill="{INK}"/>' + p, css)


def era(n, m):
    b, y = head(m, "My part of it", "What I have built, fixed and measured in ERA V5 so far.")
    title = f'My part of it. {n["lab"]} merged pull requests in ERA V5. ' + ". ".join(f"{k}: {v}" for k, v in ERA) + "."
    if m:
        p = T(36, y + 140, n["lab"], 140, "display", PAPER) + T(36, y + 196, "merged pull requests", 30, "display", PAPER)
        p += T(36, y + 238, "ERA V5, The School of AI. 12 teams, in the open.", 20, "sans", PALE) + f'<path d="M36 {y + 278}H564" stroke="{SOFT}"/>'
        yy = y + 326
        for k, v in ERA:
            p += T(36, yy, k, 22, "sansb", MINT) + T(36, yy + 30, v, 21, "sans", PAPER)
            yy += 78
        return sheet(SLIM, yy + 6, title, b + f'<rect y="{y}" width="600" height="{yy - y - 30}" fill="{INK}"/>' + p, WAVE_CSS)
    b += f'<rect x="64" y="190" width="1072" height="372" fill="{INK}"/>' + T(112, 336, n["lab"], 150, "display", PAPER) + T(112, 394, "merged pull requests", 29, "display", PAPER)
    b += T(112, 446, "ERA V5, The School of AI", 19, "sans", PALE) + T(112, 474, "12 teams, built in the open", 19, "sans", PALE) + f'<path d="M462 232V520" stroke="{SOFT}"/>'
    for i, (k, v) in enumerate(ERA):
        yy = 250 + i * 53
        b += (f'<circle class="pu" style="animation-delay:{i * .48:.2f}s" cx="500" cy="{yy - 6}" r="4.5" fill="{MINT}"/>'
              + T(520, yy, k, 20, "sansb", PAPER) + T(672, yy, v, 20, "sans", PALE))
    return sheet(WIDE, 600, title, b, WAVE_CSS + PULSE)


def sglang(n, m):
    state = {"OPEN": "In review, not merged yet.", "MERGED": "Merged.", "CLOSED": "Closed without merging."}[n["sgl"]]
    s = "Continues FeSens's fix so that ERNIE-4.5 models send each token to the right experts. " + state
    title = "SGLang. " + s + " Expert agreement up from 67.6% to 93.6%."
    if m:
        d, y = para(36, 82, s, 21, 528, 29)
        b = T(36, 44, "SGLang, open source", 29, "display") + d + T(36, y + 62, "93.6%", 46, "display") + T(190, y + 58, "expert agreement, up from 67.6%", 19, "sans", SOFT)
        return sheet(SLIM, y + 96, title, b)
    d, _ = para(408, 40, s, 20, 420, 27)
    b = (T(64, 50, "SGLang, open source", 28, "display") + d + f'<path d="M852 16V106" stroke="{TEAL}" stroke-width="2"/>'
         + T(876, 60, "93.6%", 46, "display") + T(876, 92, "expert agreement, up from 67.6%", 16.5, "sans", SOFT))
    return sheet(WIDE, 140, title, b)


def band(title, sub):
    def draw(n, m):
        b, y = head(m, title, sub)
        return sheet(SLIM if m else WIDE, y - 18 if m else 168, f"{title}. {sub}", b, WAVE_CSS)
    return draw


def edges(i, m):  # cards sit in pairs on a computer and one under another on a phone
    return (36, 528) if m else ((18 if i % 2 else 64), 518)


def project(i):
    name, _, desc, facts = PROJECTS[i]

    def draw(n, m):
        x, w = edges(i, m)
        b = f'<rect x="{x}" y="10" width="{w}" height="216" fill="{DEEP}"/><rect x="{x}" y="10" width="5" height="216" fill="{TEAL if i % 3 else VIOLET}"/>'
        b += T(x + 32, 60, name, 29, "display") + para(x + 32, 96, desc, 20, w - 60, 27)[0]
        for j, (a, t) in enumerate(facts):
            b += T(x + 32 + j * 250, 190, a, 42, "display") + T(x + 44 + j * 250 + width(a, 42, "display"), 188, t, 16.5, "sans", SOFT)
        return sheet(SLIM, 236, f"{name}: {desc} " + ", ".join(f"{a} {t}" for a, t in facts), b)
    return draw


def live(i):
    name, desc = LIVE[i]

    def draw(n, m):
        x, w = edges(i, m)
        b = (f'<rect x="{x + .75}" y="10.75" width="{w - 1.5}" height="130" fill="none" stroke="{RULE}" stroke-width="1.5"/>'
             f'<circle class="pu" style="animation-delay:{i * .4:.1f}s" cx="{x + 46}" cy="75" r="23" fill="{VIOLET}"/><path d="M{x + 40} 64l17 11l-17 11z" fill="{PAPER}"/>'
             + T(x + 92, 54, name, 26, "display") + para(x + 92, 86, desc, 19.5, w - 116, 27)[0])
        return sheet(SLIM, 152, f"{name}: {desc}", b, PULSE.replace(".35", ".7"))
    return draw


def flow(n, m):
    x, w = edges(0, m)
    b = T(x, 52, "How Avikala reads a page", 28, "display")
    for i, (k, v) in enumerate(FLOW):
        y = 84 + i * 84
        b += (f'<rect x="{x}" y="{y}" width="{w}" height="58" fill="{DEEP}"/>'
              f'<rect class="st" style="animation-delay:{i * 1.5}s" x="{x}" y="{y}" width="{w}" height="58" fill="{MINT}" opacity="0"/>'
              + T(x + 22, y + 37, k, 22, "display") + T(x + 140, y + 36, v, 19.5, "sans", INK))
        if i:
            b += f'<path d="M{x + 60} {y - 24}V{y - 5}m-6 -7l6 7l6 -7" fill="none" stroke="{TEAL}" stroke-width="2"/>'
    return sheet(SLIM, 510, "How Avikala reads a page. " + ". ".join(f"{k}: {v}" for k, v in FLOW) + ".", b, STEP_CSS)


def ring(n, m):
    x, w = edges(1, m)
    cx, cy, r = x + w / 2, 290, 142
    b = T(x, 52, "How nanoserve serves many at once", 28, "display")
    b += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{RULE}" stroke-width="2"/>'
          f'<g transform="translate({cx} {cy})"><circle class="or move" cy="{-r}" r="8" fill="{VIOLET}"/></g>')
    b += T(cx, cy - 2, "One step", 26, "display", INK, "middle") + T(cx, cy + 26, "then again", 19, "sans", SOFT, "middle")
    for i, (k, v) in enumerate(LOOP):
        a = math.radians(i * 72 - 90)
        b += (f'<g transform="translate({cx + (r + 26) * math.cos(a):.0f} {cy + r * math.sin(a):.0f})"><rect x="-74" y="-31" width="148" height="62" fill="{DEEP}"/>'
              f'<rect class="st" style="animation-delay:{i * 1.5}s" x="-74" y="-31" width="148" height="62" fill="{MINT}" opacity="0"/>'
              + T(0, -4, k, 20, "display", INK, "middle") + T(0, 19, v, 17, "sans", SOFT, "middle") + "</g>")
    return sheet(SLIM, 510, "How nanoserve serves many requests at once: a loop of five steps. " + ", ".join(k for k, _ in LOOP) + ".", b,
                 STEP_CSS + ".or{animation:or 7.5s linear infinite}@keyframes or{to{transform:rotate(360deg)}}")


def news(i):
    def draw(n, m):
        name = PROJECTS[i][0]
        title, day = n["news"][i]
        d = date.fromisoformat(day)
        when = f"{d.day} {d:%b}"
        if m:
            t, y = para(36, 74, cut(title, 20, 980), 20, 528, 27)
            b = f'<path d="M36 1H564" stroke="{RULE}"/>' + T(36, 42, name, 24, "display") + T(564, 42, when, 18, "sansb", TEAL, "end") + t
            return sheet(SLIM, y + 26, f"{name}, {when}: {title}", b)
        b = (f'<path d="M64 1H1136" stroke="{RULE}"/>' + T(64, 43, name, 24, "display") + T(408, 42, cut(title, 20, 610), 20, "sans", SOFT)
             + T(1136, 42, when, 18, "sansb", TEAL, "end"))
        return sheet(WIDE, 68, f"{name}, {when}: {title}", b)
    return draw


def stack(n, m):
    b, y = head(m, "What I work with", "Tools behind the work on this page.")
    k = 0
    for r, (name, items) in enumerate(STACK):
        if m:
            b += T(36, y + 8, name, 30, "display") + f'<path d="M{50 + width(name, 30, "display"):.0f} {y - 1}H564" stroke="{RULE}"/>'
        else:
            y = 196 + r * 136
            b += f'<path d="M64 {y - 16}H1136" stroke="{RULE if r else INK}" stroke-width="{1 if r else 1.5}"/>' + T(64, y + 48, name, 30, "display")
        for i, it in enumerate(items):
            slug, label = it.split(":")
            x, yy = (124 + i % 3 * 176, y + 40 + i // 3 * 118) if m else (286 + i * 156, y + 8)
            ic = ICONS.get(slug)
            if ic:
                full = "#" + (ic["hex"] or "FF9900")
                col = next((shade(full, f) for f in (1, .68) if contrast(shade(full, f), PAPER) >= 2.6), INK)
                art = f'<path transform="translate({x - 21} {yy}) scale(1.75)" d="{ic["d"]}" fill="{col}"/>'
            else:
                art = T(x, yy + 33, "SGL", 32, "sansb", INK, "middle")
            b += f'<g class="lf" style="animation-delay:{k * .3:.1f}s">{art}{T(x, yy + 76, label, 18, "sans", SOFT, "middle")}</g>'
            k += 1
        y += 290
    return sheet(SLIM if m else WIDE, y - 14 if m else 604, "Tools I use. " + ". ".join(f"{g}: " + ", ".join(i.split(":")[1] for i in it) for g, it in STACK) + ".", b,
                 WAVE_CSS + ".lf{animation:lf 5.4s ease-in-out infinite}@keyframes lf{0%,14%,100%{transform:none}7%{transform:translateY(-7px)}}")


def skyline(n, m):
    h0, y0 = head(m, "What I have been up to", "The last 16 weeks. Each tower is one day, on a square-root scale.")
    weeks = n["weeks"][-16:]
    dx, dy, ox, oy = (16.2, 8.1, 142, 158) if m else (20, 10, 182, 168)
    days = [d for w in weeks for d in w]
    lv, top, b = levels(days), max(c for *_, c in days) or 1, ""
    for i, w in enumerate(weeks):
        b += f'<g class="wk" style="animation-delay:{i * .11:.2f}s">'
        for _, wd, c in w:
            x, y, h, col = ox + (i - wd) * dx, oy + (i + wd) * dy, 4 + (128 * math.sqrt(c / top) if c else 0), CELLS[lv(c)]
            p, q = dx * .92, dy * .92
            b += (f'<path d="M{x - p:.1f} {y - h:.1f}V{y:.1f}L{x:.1f} {y + q:.1f}V{y + q - h:.1f}Z" fill="{shade(col, .72)}"/>'
                  f'<path d="M{x + p:.1f} {y - h:.1f}V{y:.1f}L{x:.1f} {y + q:.1f}V{y + q - h:.1f}Z" fill="{shade(col, .54)}"/>'
                  f'<path d="M{x - p:.1f} {y - h:.1f}L{x:.1f} {y - q - h:.1f}L{x + p:.1f} {y - h:.1f}L{x:.1f} {y + q - h:.1f}Z" fill="{col}"/>')
        b += "</g>"
    x, right, up = (26.4, 413.6, 298) if m else (588, 833, 0)
    b += T(x, 134 + up, f'{n["total"]:,}', 46, "display") + T(x, 160 + up, "contributions in the past year", 14.5, "sans", SOFT)
    big = max(v for _, v in n["split"]) or 1
    for i, (k, v) in enumerate(n["split"]):
        y = 200 + up + i * 44
        b += (T(x, y, k, 14.5, "sans", SOFT) + T(right, y, f"{v:,}", 14.5, "sansb", INK, "end")
              + f'<rect x="{x}" y="{y + 8}" width="{right - x:.1f}" height="7" rx="3.5" fill="{DEEP}"/>'
                f'<rect x="{x}" y="{y + 8}" width="{(right - x) * v / big:.1f}" height="7" rx="3.5" fill="{TEAL}"/>')
    off = y0 - 170 if m else 62
    return sheet(SLIM if m else WIDE, 900 + off if m else 586, f'Contribution skyline for the last 16 weeks. {n["total"]:,} contributions in the past year: '
                 + ", ".join(f"{v:,} {k.lower()}" for k, v in n["split"]) + ".", h0 + f'<g transform="translate(0 {off}) scale({K:.4f})">{b}</g>',
                 WAVE_CSS + ".wk{animation:w 5.5s ease-in-out infinite}@keyframes w{0%,16%,100%{transform:none}8%{transform:translateY(-7px)}}")


def snake(n, m):
    w0, pitch, size, tall, length = 440 if m else 880, 14.9, 12.2, 158, 5
    weeks = n["weeks"][-26 if m else 0:]
    cols, lv = len(weeks), levels([d for w in weeks for d in w])
    ox, oy = (w0 - cols * pitch) / 2 + 1, 22
    todo = {(i, wd) for i, w in enumerate(weeks) for _, wd, c in w if c}
    at, path, eaten = (0, 0), [(0, 0)], {}
    if at in todo:
        todo.discard(at)
        eaten[at] = 0
    while todo:  # walk to the nearest day that still has work in it
        prev, q, body, goal = {at: None}, deque([at]), set(path[-length:-1]), None
        while q:
            c = q.popleft()
            if c in todo:
                goal = c
                break
            for d in ((1, 0), (0, 1), (0, -1), (-1, 0)):
                t = (c[0] + d[0], c[1] + d[1])
                if -1 <= t[0] <= cols and -1 <= t[1] <= 7 and t not in prev and t not in body:
                    prev[t] = c
                    q.append(t)
        if goal is None:
            break
        hop = []
        while goal != at:
            hop.append(goal)
            goal = prev[goal]
        for c in reversed(hop):
            path.append(c)
            if c in todo:
                todo.discard(c)
                eaten[c] = len(path) - 1
        at = path[-1]
    path += [(at[0], y) for y in range(at[1] + 1, 12)]  # leave through the bottom edge
    dt = .085
    total = (len(path) + 22) * dt

    def pct(s):
        return s * dt / total * 100

    def move(c):
        return f"{{transform:translate({c[0] * pitch:.1f}px,{c[1] * pitch:.1f}px)}}"

    def turns(i):
        a, b, c = path[i - 1], path[i], path[i + 1]
        return (c[0] - b[0], c[1] - b[1]) != (b[0] - a[0], b[1] - a[1])

    css, b = "", ""
    for i, w in enumerate(weeks):
        for _, wd, c in w:
            k, cl = lv(c), ""
            if (i, wd) in eaten:
                s, e = pct(eaten[(i, wd)]), f"e{i}-{wd}"
                cl = f' class="{e}"'
                css += (f".{e}{{animation:{e} {total:.2f}s linear infinite}}@keyframes {e}{{0%,{s:.2f}%{{fill:{CELLS[k]}}}"
                        f"{min(s + .3, 97):.2f}%,97%{{fill:{CELLS[0]}}}100%{{fill:{CELLS[k]}}}}}")
            b += f'<rect{cl} x="{ox + i * pitch:.1f}" y="{oy + wd * pitch:.1f}" width="{size}" height="{size}" rx="3" fill="{CELLS[k]}"/>'
    keys = "".join(f"{pct(i):.2f}%{move(c)}" for i, c in enumerate(path) if i in (0, len(path) - 1) or turns(i))
    css += f".s{{animation:s {total:.2f}s linear infinite backwards}}@keyframes s{{{keys}100%{move(path[-1])}}}"
    for j in reversed(range(length)):
        z = size + 1.5 - j * 1.5
        b += (f'<rect class="s move" style="animation-delay:{j * dt:.3f}s" x="{ox + (size - z) / 2:.1f}" y="{oy + (size - z) / 2:.1f}" width="{z:g}" height="{z:g}" '
              f'rx="{4 if j else 5}" fill="{INK if j else VIOLET}"/>')
    first, final = (date.fromisoformat(d).strftime("%b %Y") for d in (weeks[0][0][0], weeks[-1][-1][0]))
    b += T(ox, 146, first, 13.5, "sans", SOFT) + T(w0 - ox + 1, 146, final, 13.5, "sans", SOFT, "end")
    return sheet(SLIM if m else WIDE, round(tall * K), "Contribution graph with a snake eating every active day.", f'<g transform="scale({K:.4f})">{b}</g>', css)


def streak(n, m):
    x, w = edges(0, m)
    run = best = 0
    per = [0] * 7
    for _, wd, c in (d for wk in n["weeks"] for d in wk):
        run = run + 1 if c else 0
        best = max(best, run)
        per[wd] += c
    b = f'<rect x="{x}" y="10" width="{w}" height="270" fill="{DEEP}"/>' + T(x + 30, 104, best, 78, "display")
    b += "".join(T(x + 30, 138 + i * 25, s, 19, "sans", SOFT) for i, s in enumerate(("days in a row,", "my longest streak", "in the past year")))
    top = max(per) or 1
    for i, d in enumerate("SMTWTFS"):
        cx, h = x + 236 + i * 40, 150 * per[i] / top
        b += (f'<rect x="{cx - 13}" y="{228 - h:.1f}" width="26" height="{h:.1f}" fill="{TEAL}"/>' + T(cx, 220 - h, per[i], 14, "sansb", INK, "middle")
              + T(cx, 254, d, 17, "sans", SOFT, "middle"))
    b += T(x + 30, 254, "By weekday", 17, "sansb", TEAL)
    return sheet(SLIM, 296, f"Longest streak in the past year: {best} days. Contributions by weekday, Sunday first: " + ", ".join(map(str, per)) + ".", b)


def langs(n, m):
    x, w = edges(1, m)
    tot = sum(v for _, v in n["langs"]) or 1
    top = [(k, v / tot) for k, v in n["langs"][:3]]
    top.append(("Other", 1 - sum(v for _, v in top)))
    cols, at = (TEAL, VIOLET, INK, MINT), x + 30
    b = f'<rect x="{x}" y="10" width="{w}" height="270" fill="{DEEP}"/>' + T(x + 30, 58, "Languages in the six projects above", 23, "display")
    for i, ((k, v), c) in enumerate(zip(top, cols)):
        ww, y = max(4, (w - 60) * v - 2), 140 + i * 30
        b += f'<rect x="{at:.1f}" y="80" width="{ww:.1f}" height="22" fill="{c}"/>'
        at += ww + 2
        b += f'<rect x="{x + 30}" y="{y - 13}" width="15" height="15" fill="{c}"/>' + T(x + 56, y, k, 19) + T(x + w - 30, y, f"{v * 100:.1f}%", 19, "sansb", INK, "end")
    b += T(x + 30, 264, "By size of code. Notebooks and page markup left out.", 16.5, "sans", SOFT)
    return sheet(SLIM, 296, "Languages in my six projects, by size of code: " + ", ".join(f"{k} {v * 100:.1f}%" for k, v in top) + ".", b)


def career(n, m):
    b, y = head(m, "How I got here", "Ten years of other people's data before I started training models.")
    y1 = y = y if m else 218
    dot, last = 46 if m else 316, y
    for i, (when, where, what) in enumerate(CAREER):
        b += f'<circle{"" if i else " class=" + chr(34) + "pu" + chr(34)} cx="{dot}" cy="{y - 8}" r="7" fill="{TEAL if i else VIOLET}"/>'
        if m:
            b += T(72, y, when, 18, "sansb", TEAL) + T(72, y + 32, where, 27, "display")
            t, y2 = para(72, y + 64, what, 20, 492, 27)
        else:
            b += T(64, y, when, 21, "sansb", TEAL) + T(352, y, where, 28, "display")
            t, y2 = para(352, y + 33, what, 20, 784, 27)
        b, last, y = b + t, y, y2 + 60
    line = f'<path d="M{dot} {y1 - 8}V{last - 8}" stroke="{RULE}" stroke-width="2"/>'
    return sheet(SLIM if m else WIDE, y - 22, "How I got here. " + " ".join(f"{a}: {c}. {d}" for a, c, d in CAREER), line + b, WAVE_CSS + PULSE)


def note(n, m):
    s, src = NOTES[date.fromisoformat(n["day"]).toordinal() % len(NOTES)]
    w, size, room, lead = (SLIM, 32, 500, 42) if m else (WIDE, 38, 900, 50)
    t, y = para(w / 2, 106, s, size, room, lead, "display", INK, "middle")
    return sheet(w, y + 88, f"From my lab notes: {s} ({src})", wave(w) + t + T(w / 2, y + 44, "From my lab notes: " + src, 19, "sansb", TEAL, "middle"), WAVE_CSS)


def footer(n, m):
    b = f'<circle class="pu" cx="{44 if m else 70}" cy="48" r="7" fill="#A48BD6"/>' + T(68 if m else 98, 55, "Open to LLM engineering roles", 22, "sansb", PAPER)
    b += T(564 if m else 1136, 55, "Write to me", 21, "sans", PALE, "end")
    return sheet(SLIM if m else WIDE, 96, "Open to LLM engineering roles. Write to me.", b, PULSE, INK)


def button(label, solid):
    w = round(width(label, 17, "sansb") + 52)
    b = (f'<rect x="1.2" y="1.2" width="{w - 2.4}" height="45.6" rx="22.8" fill="{INK if solid else PAPER}" stroke="{MINT if solid else INK}" stroke-width="1.6"/>'
         + T(w / 2, 30, label, 17, "sansb", PAPER if solid else INK, "middle"))
    return sheet(w, 48, label, b).replace(f'<rect width="{w}" height="48" fill="{PAPER}"/>', "", 1)


FULL = {"hero": hero, "about": about, "model": model, "era": era, "sglang": sglang, "stack": stack, "skyline": skyline, "snake": snake, "career": career, "note": note, "footer": footer,
        "h-built": band("Things I have built", "Open source. Click any one to open it."),
        "h-live": band("Experiments you can play with", "Each one is a live page about a real training run or a real system."),
        "h-how": band("How they work", "Two of the projects, in motion."),
        "h-news": band("Fresh off the bench", "My newest merged change in each project. Updates every day."),
        **{f"news-{i}": news(i) for i in range(NEWS)}}
HALF = {**{f"project-{i}": project(i) for i in range(len(PROJECTS))}, **{f"live-{i}": live(i) for i in range(len(LIVE))},
        "flow": flow, "ring": ring, "streak": streak, "langs": langs}


def main():
    n = numbers("--offline" in sys.argv)
    OUT.mkdir(exist_ok=True)
    for name, draw in {**FULL, **HALF}.items():
        for m in (False, True):
            s = draw(n, m)
            if name in HALF:  # natural size does the layout: 423 px fits two in a row, 1200 px fills the row
                s = re.sub(r'width="600" height="([\d.]+)"', lambda g: 'width="%g" height="%g"' % ((1200, float(g[1]) * 2) if m else (423, float(g[1]) * .705)), s, count=1)
            (OUT / f"{name}{'-phone' if m else ''}.svg").write_text(s)
    for i, label in enumerate(("Portfolio", "Dahara AI Labs", "LinkedIn", "Email", "Resume")):
        (OUT / f"btn-{label.lower().replace(' ', '-')}.svg").write_text(button(label, i == 0))
    files = list(OUT.glob("*.svg"))
    print(len(files), "graphics,", sum(f.stat().st_size for f in files) // 1024, "KB")


if __name__ == "__main__":
    main()
