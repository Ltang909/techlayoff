#!/usr/bin/env python3
"""Build one page per layoff from templates/layoff-page.html and data/layoff-pages.json.

Run from the repo root:  python3 tools/build_layoff_pages.py
It writes layoffs/<slug>/index.html for every entry, and refreshes the layoff
cards on the homepage and on /layoffs/. Newest entries go first in the JSON.
Commit the generated files; Hostinger serves them as-is. No dependencies.
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://techlayoffclub.com"
e = lambda s: html.escape(str(s), quote=True)
js = lambda v: json.dumps(v, ensure_ascii=False).replace("</", "<\\/")

# Sources every page uses, after the company-specific ones
SHARED_SOURCES = [
    ["US Dept. of Labor: Self-Employment Assistance", "https://oui.doleta.gov/unemploy/self.asp", ""],
    ["New York DOL: Self-Employment Assistance Program", "https://dol.ny.gov/SEAP", ""],
    ["Washington ESD: Self-Employment Assistance program", "https://esd.wa.gov/node/205", ""],
    ["Ontario: Better Jobs Ontario", "https://www.ontario.ca/page/better-jobs-ontario", ""],
    ["Ontario: Starter Company Plus", "https://www.ontario.ca/page/starter-company-plus", ""],
    ["Government of Canada: EI and self-employment", "https://www.canada.ca/en/employment-social-development/programs/ei/ei-list/self-employed-farmers-independent-workers.html", ""],
    ["Australia DEWR: Self-Employment Assistance services", "https://www.dewr.gov.au/self-employment-assistance/self-employment-assistance-services", ""],
    ["GOV.UK: Start Up Loans", "https://www.gov.uk/start-up-loans", ""],
    ["UWV: starting a business with a start period", "https://www.uwv.nl/particulieren/eigen-bedrijf-starten/starten-vanuit-ww-uitkering/ik-wil-eigen-bedrijf-starten/detail/mogelijkheden-om-bedrijf-te-starten-vanuit-ww/ik-begin-mijn-bedrijf-met-startperiode", ""],
    ["Arbetsförmedlingen: start-up allowance", "https://arbetsformedlingen.se/other-languages/english-engelska/extra-stod/stod-a-o/starta-eget-stod-till-start-av-naringsverksamhet", ""],
    ["Cleverhack: 2026/2027 programs for founders", "https://cleverhack.com/2026-ai-startup-founder-resources", "Basis Fellowship, CoFound Solo"],
    ["Finta: startup grants master list", "https://finta.ai/blog/startup-grants", "O'Shaughnessy, Activate"],
    ["NYCEDC: Founder Fellowship", "https://edc.nyc/founder-fellowship", ""],
]


def source_items(items):
    out = []
    for t, u, note in items:
        n = f" <span>· {e(note)}</span>" if note else ""
        out.append(f'<li><a href="{e(u)}" target="_blank" rel="noopener">{e(t)}</a>{n}</li>')
    return "\n".join(out)


def page(tpl, c):
    things = "\n".join(
        f'<div class="g"><span class="num">0{i}</span><b>{e(h)}</b><span>{e(p)}</span></div>'
        for i, (h, p) in enumerate(c["things"], 1))
    fill = {
        "{{TITLE}}": e(f"Laid off from {c['name']}? Here's what's open to you | Tech Layoff Club"),
        "{{DESC}}": e(c["desc"]),
        "{{CANON}}": e(f"{SITE}/layoffs/{c['slug']}/"),
        "{{NAME}}": e(c["name"]),
        "{{DATE}}": e(c["date"]),
        "{{H1}}": e(c["h1"]),
        "{{LEAD}}": e(c["lead"]),
        "{{THINGS}}": things,
        "{{STRIP}}": e(c["strip"]),
        "{{IDEAS_SUB}}": e(c["ideasSub"]),
        "{{IDEAS_JSON}}": js([{**i, **{k: e(i[k]) for k in "khpsw"}, "pay": [[e(t), u] for t, u in i["pay"]]} for i in c["ideas"]]),
        "{{EXTRA_OPPS}}": js([{**o, "n": e(o["n"]), "amt": e(o["amt"]), "d": e(o["d"]), "tags": [e(t) for t in o["tags"]]} for o in c["extraOpps"]]),
        "{{SOURCES}}": source_items(c["sources"] + SHARED_SOURCES),
        "{{DEFAULT_PLACE}}": js(c["defaultPlace"]),
    }
    out = tpl
    for k, v in fill.items():
        assert k in out, k
        out = out.replace(k, v)
    assert "{{" not in out, "unfilled placeholder"
    return out


def card(c):
    return (f'<a class="lc" href="/layoffs/{e(c["slug"])}/"><div class="orb"></div><div><span class="mark">{e(c["name"])}</span>'
            f'<h3>{e(c["h1"])}</h3></div><div class="meta"><span>{e(c["card"])}</span><b>Open page →</b></div></a>')


def refresh_cards(path, cards, keep_soon=True):
    s = open(path).read()
    m = re.search(r'(<div class="lgrid">\n)(.*?)(\n<div class="lc soon">|\n</div>\n)', s, re.S)
    assert m, f"no layoff grid in {path}"
    s = s[:m.start(2)] + "\n".join(cards) + s[m.end(2):]
    open(path, "w").write(s)


tpl = open(os.path.join(ROOT, "templates", "layoff-page.html")).read()
data = json.load(open(os.path.join(ROOT, "data", "layoff-pages.json")))
for c in data:
    d = os.path.join(ROOT, "layoffs", c["slug"])
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(page(tpl, c))
    print("built", c["slug"])
refresh_cards(os.path.join(ROOT, "layoffs", "index.html"), [card(c) for c in data])
refresh_cards(os.path.join(ROOT, "index.html"), [card(c) for c in data[:2]])
print("refreshed cards")
