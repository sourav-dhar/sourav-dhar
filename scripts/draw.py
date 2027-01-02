#!/usr/bin/env python3
"""Draws every graphic on this profile, in a wide and a phone version, into art/.

    python3 scripts/draw.py            fetch live numbers (needs GITHUB_TOKEN), then draw
    python3 scripts/draw.py --offline  draw from the numbers saved last time

Standard library only. Fonts, logos, pictures and saved numbers live in scripts/assets.
README.md is written by hand, and the 3D films (open, work, me, model3d, experts, attention) are rendered elsewhere. This script touches neither.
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


FONTS, WIDTHS, ICONS, PICS = load("fonts.json"), load("widths.json"), load("icons.json"), load("pictures.json")
# warm plaster, ink and one clay accent, shared with daharalabs.com
PAPER, DEEP, RULE, INK, SOFT = "#E9E2D6", "#DDD4C5", "#CBC1B0", "#1F1B16", "#5D5549"
CLAY, BALL, BLUSH = "#A8441F", "#BC5330", "#E6BFA9"  # text on paper, solid shapes, tint behind text
PANEL, LINE, TAUPE = "#F3EEE5", "#D3CABB", "#8D8374"  # a raised sheet, and what is drawn on it
TOWER = ["#DCD3C4", "#F0E5D4", "#F0E5D4", "#F0E5D4", "#C2653F"]
CELLS = ["#DCD3C4", "#E2BDA6", "#D69776", "#C2653F", "#8C3A1B"]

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
    return (sum(WIDTHS[font].get(c, .6) for c in str(s)) - (.018 * len(str(s)) if font == "display" else 0)) * size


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


FAMILY = {"display": ("SD Display", 400, "Georgia,'Times New Roman',serif"), "sans": ("SD Sans", 400, "Helvetica,Arial,sans-serif"),
          "sansb": ("SD Sans", 600, "Helvetica,Arial,sans-serif"), "mono": ("SD Mono", 400, "Menlo,Consolas,monospace"),
          "monob": ("SD Mono", 700, "Menlo,Consolas,monospace")}


def sheet(w, h, title, body, css="", bg=PAPER):
    faces = "".join(f"@font-face{{font-family:'{n}';font-weight:{wt};src:url(data:font/woff2;base64,{FONTS[k]}) format('woff2')}}"
                    f".{k}{{font-family:'{n}',{fb};font-weight:{wt}{';letter-spacing:-.018em' if k == 'display' else ''}}}"
                    for k, (n, wt, fb) in FAMILY.items() if f'class="{k}"' in body)
    t = escape(title, quote=True)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h:g}" width="{w}" height="{h:g}" role="img" aria-label="{t}"><title>{t}</title>'
            f"<style>{faces}{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.move{{display:none}}}}</style>"
            f'<defs><pattern id="grain" width="96" height="96" patternUnits="userSpaceOnUse"><image width="96" height="96" href="data:image/png;base64,{PICS["grain"]}"/></pattern></defs>'
            f'<rect width="{w}" height="{h:g}" fill="{bg}"/>{body}<rect width="{w}" height="{h:g}" fill="url(#grain)"/></svg>\n')


PINS_CSS = ".pn{animation:pn 7s ease-in-out infinite}@keyframes pn{0%,44%,100%{transform:none}14%{transform:translateY(-13px)}26%{transform:translateY(3px)}34%{transform:translateY(-2px)}}"
PULSE = ".pu{animation:pu 2.4s ease-in-out infinite}@keyframes pu{50%{opacity:.35}}"
STEP_CSS = ".st{animation:st 7.5s linear infinite backwards}@keyframes st{0%{opacity:0}3%,17%{opacity:.75}21%,100%{opacity:0}}"


def pins(w):
    """A row of plaster pins along the top. Now and then a wave runs through it."""
    step, out = 15, ""
    for k in range(w // step + 1):
        x, y = k * step, 23 + 2.2 * math.sin(k * 1.7) + 1.6 * math.sin(k * .6)
        out += (f'<g class="pn" style="animation-delay:{k * .055:.2f}s"><path d="M{x + 1} {y:.1f}h13v40h-13z" fill="#CFC5B4"/><path d="M{x + 1} {y:.1f}h9.5v40h-9.5z" fill="#D9D0C1"/>'
                f'<path d="M{x + 1} {y:.1f}l2.4 -4.6h13l-2.4 4.6z" fill="#F6F2EA"/></g>')
    return f'<g>{out}</g><rect y="36" width="{w}" height="40" fill="{PAPER}"/><path d="M0 36H{w}" stroke="{RULE}"/>'


def head(m, title, sub):
    """Pins, heading and one line under it. Returns the drawing and the y where content can start."""
    if not m:
        return pins(WIDE) + T(64, 100, title, 52, "display") + T(64, 142, sub, 21, "sans", SOFT), 190
    b, y = para(36, 88, title, 41, 528, 46, "display", INK)
    c, y = para(36, y + 38, sub, 21, 528, 29)
    return pins(SLIM) + b + c, y + 44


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


def era(n, m):
    b, y = head(m, "My part of it", "What I have built, fixed and measured in ERA V5 so far.")
    title = f'My part of it. {n["lab"]} merged pull requests in ERA V5. ' + ". ".join(f"{k}: {v}" for k, v in ERA) + "."
    if m:
        p = T(36, y + 140, n["lab"], 140, "display", INK) + T(36, y + 196, "merged pull requests", 30, "display", INK)
        p += T(36, y + 238, "ERA V5, The School of AI. 12 teams, in the open.", 20, "sans", SOFT) + f'<path d="M36 {y + 278}H564" stroke="{LINE}"/>'
        yy = y + 326
        for k, v in ERA:
            p += T(36, yy, k, 22, "sansb", CLAY) + T(36, yy + 30, v, 21, "sans", INK)
            yy += 78
        return sheet(SLIM, yy + 6, title, b + f'<rect y="{y}" width="600" height="{yy - y - 30}" fill="{PANEL}"/>' + p, PINS_CSS)
    b += f'<rect x="64" y="190" width="1072" height="372" rx="14" fill="{PANEL}"/>' + T(112, 336, n["lab"], 150, "display", INK) + T(112, 394, "merged pull requests", 29, "display", INK)
    b += T(112, 446, "ERA V5, The School of AI", 19, "sans", SOFT) + T(112, 474, "12 teams, built in the open", 19, "sans", SOFT) + f'<path d="M462 232V520" stroke="{LINE}"/>'
    for i, (k, v) in enumerate(ERA):
        yy = 250 + i * 53
        b += (f'<circle class="pu" style="animation-delay:{i * .48:.2f}s" cx="500" cy="{yy - 6}" r="4.5" fill="{CLAY}"/>'
              + T(520, yy, k, 20, "sansb", INK) + T(672, yy, v, 20, "sans", SOFT))
    return sheet(WIDE, 600, title, b, PINS_CSS + PULSE)


def sglang(n, m):
    state = {"OPEN": "In review, not merged yet.", "MERGED": "Merged.", "CLOSED": "Closed without merging."}[n["sgl"]]
    s = "Continues FeSens's fix so that ERNIE-4.5 models send each token to the right experts. " + state
    title = "SGLang. " + s + " Expert agreement up from 67.6% to 93.6%."
    if m:
        d, y = para(36, 82, s, 21, 528, 29)
        b = T(36, 44, "SGLang, open source", 29, "display") + d + T(36, y + 62, "93.6%", 46, "display") + T(190, y + 58, "expert agreement, up from 67.6%", 19, "sans", SOFT)
        return sheet(SLIM, y + 96, title, b)
    d, _ = para(408, 40, s, 20, 420, 27)
    b = (T(64, 50, "SGLang, open source", 28, "display") + d + f'<path d="M852 16V106" stroke="{CLAY}" stroke-width="2"/>'
         + T(876, 60, "93.6%", 46, "display") + T(876, 92, "expert agreement, up from 67.6%", 16.5, "sans", SOFT))
    return sheet(WIDE, 140, title, b)


def band(title, sub):
    def draw(n, m):
        b, y = head(m, title, sub)
        return sheet(SLIM if m else WIDE, y - 18 if m else 168, f"{title}. {sub}", b, PINS_CSS)
    return draw


def edges(i, m):  # cards sit in pairs on a computer and one under another on a phone
    return (36, 528) if m else ((18 if i % 2 else 64), 518)


def project(i):
    name, slug, desc, facts = PROJECTS[i]

    def draw(n, m):
        x, w = edges(i, m)
        h = w / 2
        b = (f'<clipPath id="c"><rect x="{x}" y="10" width="{w}" height="{h:g}" rx="12"/></clipPath><g clip-path="url(#c)"><image x="{x}" y="10" width="{w}" height="{h:g}" '
             f'href="data:image/webp;base64,{PICS[slug.split("/")[1]]}"/></g>')
        b += T(x, h + 58, name, 32, "display") + para(x, h + 92, desc, 20, w - 6, 27)[0]
        for j, (a, t) in enumerate(facts):
            b += T(x + j * 250, h + 178, a, 42, "display", CLAY) + T(x + 12 + j * 250 + width(a, 42, "display"), h + 176, t, 16.5, "sans", SOFT)
        return sheet(SLIM, h + 222, f"{name}: {desc} " + ", ".join(f"{a} {t}" for a, t in facts), b)
    return draw


def live(i):
    name, desc = LIVE[i]

    def draw(n, m):
        x, w = edges(i, m)
        b = (f'<rect x="{x + .75}" y="10.75" width="{w - 1.5}" height="130" rx="12" fill="none" stroke="{RULE}" stroke-width="1.5"/>'
             f'<circle class="pu" style="animation-delay:{i * .4:.1f}s" cx="{x + 46}" cy="75" r="23" fill="{BALL}"/><path d="M{x + 40} 64l17 11l-17 11z" fill="{PAPER}"/>'
             + T(x + 92, 54, name, 26, "display") + para(x + 92, 86, desc, 19.5, w - 116, 27)[0])
        return sheet(SLIM, 152, f"{name}: {desc}", b, PULSE.replace(".35", ".7"))
    return draw


def flow(n, m):
    x, w = edges(0, m)
    b = T(x, 52, "How Avikala reads a page", 28, "display")
    for i, (k, v) in enumerate(FLOW):
        y = 84 + i * 84
        b += (f'<rect x="{x}" y="{y}" width="{w}" height="58" rx="8" fill="{DEEP}"/>'
              f'<rect class="st" style="animation-delay:{i * 1.5}s" x="{x}" y="{y}" width="{w}" height="58" rx="8" fill="{BLUSH}" opacity="0"/>'
              + T(x + 22, y + 37, k, 22, "display") + T(x + 138, y + 36, v, 18.5, "sans", INK))
        if i:
            b += f'<path d="M{x + 60} {y - 24}V{y - 5}m-6 -7l6 7l6 -7" fill="none" stroke="{CLAY}" stroke-width="2"/>'
    return sheet(SLIM, 510, "How Avikala reads a page. " + ". ".join(f"{k}: {v}" for k, v in FLOW) + ".", b, STEP_CSS)


def ring(n, m):
    x, w = edges(1, m)
    cx, cy, r = x + w / 2, 290, 142
    b = T(x, 52, "How nanoserve serves many at once", 28, "display")
    b += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{RULE}" stroke-width="2"/>'
          f'<g transform="translate({cx} {cy})"><circle class="or move" cy="{-r}" r="8" fill="{BALL}"/></g>')
    b += T(cx, cy - 2, "One step", 26, "display", INK, "middle") + T(cx, cy + 26, "then again", 19, "sans", SOFT, "middle")
    for i, (k, v) in enumerate(LOOP):
        a = math.radians(i * 72 - 90)
        b += (f'<g transform="translate({cx + (r + 26) * math.cos(a):.0f} {cy + r * math.sin(a):.0f})"><rect x="-74" y="-31" width="148" height="62" rx="8" fill="{DEEP}"/>'
              f'<rect class="st" style="animation-delay:{i * 1.5}s" x="-74" y="-31" width="148" height="62" rx="8" fill="{BLUSH}" opacity="0"/>'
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
            b = f'<path d="M36 1H564" stroke="{RULE}"/>' + T(36, 42, name, 24, "display") + T(564, 42, when, 18, "sansb", CLAY, "end") + t
            return sheet(SLIM, y + 26, f"{name}, {when}: {title}", b)
        b = (f'<path d="M64 1H1136" stroke="{RULE}"/>' + T(64, 43, name, 24, "display") + T(408, 42, cut(title, 20, 610), 20, "sans", SOFT)
             + T(1136, 42, when, 18, "sansb", CLAY, "end"))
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
                 PINS_CSS + ".lf{animation:lf 5.4s ease-in-out infinite}@keyframes lf{0%,14%,100%{transform:none}7%{transform:translateY(-7px)}}")


def skyline(n, m):
    h0, y0 = head(m, "What I have been up to", "The last 16 weeks. Each tower is one day, on a square-root scale.")
    weeks = n["weeks"][-16:]
    dx, dy, ox, oy = (16.2, 8.1, 142, 158) if m else (20, 10, 182, 168)
    days = [d for w in weeks for d in w]
    lv, top, b = levels(days), max(c for *_, c in days) or 1, ""
    for i, w in enumerate(weeks):
        b += f'<g class="wk" style="animation-delay:{i * .11:.2f}s">'
        for _, wd, c in w:
            x, y, h, col = ox + (i - wd) * dx, oy + (i + wd) * dy, 4 + (128 * math.sqrt(c / top) if c else 0), TOWER[lv(c)]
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
                f'<rect x="{x}" y="{y + 8}" width="{(right - x) * v / big:.1f}" height="7" rx="3.5" fill="{CLAY if v == big else TAUPE}"/>')
    off = y0 - 170 if m else 62
    return sheet(SLIM if m else WIDE, 914 + off if m else 604, f'Contribution skyline for the last 16 weeks. {n["total"]:,} contributions in the past year: '
                 + ", ".join(f"{v:,} {k.lower()}" for k, v in n["split"]) + ".", h0 + f'<g transform="translate(0 {off}) scale({K:.4f})">{b}</g>',
                 PINS_CSS + ".wk{animation:w 5.5s ease-in-out infinite}@keyframes w{0%,16%,100%{transform:none}8%{transform:translateY(-7px)}}")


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
              f'rx="{4 if j else 5}" fill="{INK if j else BALL}"/>')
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
    b = f'<rect x="{x}" y="10" width="{w}" height="270" rx="12" fill="{DEEP}"/>' + T(x + 30, 104, best, 78, "display")
    b += "".join(T(x + 30, 138 + i * 25, s, 19, "sans", SOFT) for i, s in enumerate(("days in a row,", "my longest streak", "in the past year")))
    top = max(per) or 1
    for i, d in enumerate("SMTWTFS"):
        cx, h = x + 236 + i * 40, 150 * per[i] / top
        b += (f'<rect x="{cx - 13}" y="{228 - h:.1f}" width="26" height="{h:.1f}" rx="2" fill="{CLAY if per[i] == top else TAUPE}"/>' + T(cx, 220 - h, per[i], 14, "sansb", INK, "middle")
              + T(cx, 254, d, 17, "sans", SOFT, "middle"))
    b += T(x + 30, 254, "By weekday", 17, "sansb", CLAY)
    return sheet(SLIM, 296, f"Longest streak in the past year: {best} days. Contributions by weekday, Sunday first: " + ", ".join(map(str, per)) + ".", b)


def langs(n, m):
    x, w = edges(1, m)
    tot = sum(v for _, v in n["langs"]) or 1
    top = [(k, v / tot) for k, v in n["langs"][:3]]
    top.append(("Other", 1 - sum(v for _, v in top)))
    cols, at = (BALL, INK, TAUPE, RULE), x + 30
    b = f'<rect x="{x}" y="10" width="{w}" height="270" rx="12" fill="{DEEP}"/>' + T(x + 30, 58, "Languages in the six projects above", 23, "display")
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
        b += f'<circle{"" if i else " class=" + chr(34) + "pu" + chr(34)} cx="{dot}" cy="{y - 8}" r="7" fill="{TAUPE if i else BALL}"/>'
        if m:
            b += T(72, y, when, 18, "sansb", CLAY) + T(72, y + 32, where, 27, "display")
            t, y2 = para(72, y + 64, what, 20, 492, 27)
        else:
            b += T(64, y, when, 21, "sansb", CLAY) + T(352, y, where, 28, "display")
            t, y2 = para(352, y + 33, what, 20, 784, 27)
        b, last, y = b + t, y, y2 + 60
    line = f'<path d="M{dot} {y1 - 8}V{last - 8}" stroke="{RULE}" stroke-width="2"/>'
    return sheet(SLIM if m else WIDE, y - 22, "How I got here. " + " ".join(f"{a}: {c}. {d}" for a, c, d in CAREER), line + b, PINS_CSS + PULSE)


def note(n, m):
    s, src = NOTES[date.fromisoformat(n["day"]).toordinal() % len(NOTES)]
    w, size, room, lead = (SLIM, 32, 500, 42) if m else (WIDE, 38, 900, 50)
    t, y = para(w / 2, 106, s, size, room, lead, "display", INK, "middle")
    return sheet(w, y + 88, f"From my lab notes: {s} ({src})", pins(w) + t + T(w / 2, y + 44, "From my lab notes: " + src, 19, "sansb", CLAY, "middle"), PINS_CSS)


def footer(n, m):
    b = f'<circle class="pu" cx="{44 if m else 70}" cy="48" r="7" fill="#D9714B"/>' + T(68 if m else 98, 55, "Open to LLM engineering roles", 22, "sansb", PAPER)
    b += T(564 if m else 1136, 55, "Write to me", 21, "sans", "#CFC5B4", "end")
    return sheet(SLIM if m else WIDE, 96, "Open to LLM engineering roles. Write to me.", b, PULSE, INK)


def button(label, solid):
    w = round(width(label, 17, "sansb") + 52)
    b = (f'<rect x="1.2" y="1.2" width="{w - 2.4}" height="45.6" rx="22.8" fill="{INK if solid else PAPER}" stroke="{INK}" stroke-width="1.6"/>'
         + T(w / 2, 30, label, 17, "sansb", PAPER if solid else INK, "middle"))
    return sheet(w, 48, label, b).replace(f'<rect width="{w}" height="48" fill="{PAPER}"/>', "", 1).replace(f'<rect width="{w}" height="48" fill="url(#grain)"/>', "", 1)


FULL = {"era": era, "sglang": sglang, "stack": stack, "skyline": skyline, "snake": snake, "career": career, "note": note, "footer": footer,
        "h-about": band("Who I am", "From data and AI in payments and banking to building the models themselves."),
        "h-model": band("The model we are building", "ERA V5, The School of AI: 12 engineering teams building LightningLM's successor. Training due Jan 2027."),
        "h-built": band("Things I have built", "Open source. Click any one to open it."),
        "h-live": band("Experiments you can play with", "Each one is a live page about a real training run or a real system."),
        "h-how": band("How they work", "Four of the projects, in motion."),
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
