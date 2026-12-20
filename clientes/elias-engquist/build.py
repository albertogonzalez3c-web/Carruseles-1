#!/usr/bin/env python3
"""Monta las partes del sistema de Elias a partir de sus .md.

Uso (desde la raíz del repo): python3 clientes/elias-engquist/build.py
- partes-md/<parte>.md -> partes/<parte>.html (estilo negro y blanco de Elias)
"""
import html, os, re

D = os.path.dirname(os.path.abspath(__file__))

FUENTES = {
    "partes-md/1-perfil.md": ("1-perfil.html", "Elias · Perfil"),
    "partes-md/2-mensaje.md": ("2-mensaje.html", "Elias · Mensaje y ángulos"),
    "partes-md/3-contenido.md": ("3-contenido.html", "Elias · YouTube y contenido"),
    "partes-md/4-clase-vsl.md": ("4-clase-vsl.html", "Elias · Clase y VSL"),
    "partes-md/5-precios.md": ("5-precios.html", "Elias · Precios"),
    "partes-md/6-lanzamiento-llamada.md": ("6-lanzamiento-llamada.html", "Elias · Lanzamiento y llamada"),
    "partes-md/7-oferta.md": ("7-oferta.html", "Elias · La oferta, pieza a pieza"),
}

CSS = """
:root{color-scheme:light;--bg:#f3f3f1;--card:#fff;--ink:#0d0d0d;--soft:#555;--line:#d9d9d6;--deep:#0d0d0d;--on-deep:#f5f5f5;--on-deep-soft:#b3b3b3;--red:#d0201b;--red-ink:#b3150f;--tint:#ebebe8;
--fh:"Oswald","Arial Narrow",Arial,sans-serif;--fb:"Inter","Helvetica Neue",Arial,sans-serif}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){color-scheme:dark;--bg:#0b0b0b;--card:#161616;--ink:#efefef;--soft:#a8a8a8;--line:#2b2b2b;--deep:#000;--tint:#202020;--red-ink:#ff6a63}}
:root[data-theme="dark"]{color-scheme:dark;--bg:#0b0b0b;--card:#161616;--ink:#efefef;--soft:#a8a8a8;--line:#2b2b2b;--deep:#000;--tint:#202020;--red-ink:#ff6a63}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 var(--fb);overflow-x:clip;-webkit-font-smoothing:antialiased}
.pad{padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
header.top{background:var(--deep);color:var(--on-deep);margin-top:calc(-1*env(safe-area-inset-top,0px));padding-top:calc(env(safe-area-inset-top,0px) + 40px);padding-bottom:34px}
header.top .in,main .in{max-width:960px;margin:0 auto}
header.top .who{font:600 13px/1.2 var(--fb);color:var(--on-deep-soft);margin:0 0 10px}
h1,h2,h3{font-family:var(--fh);font-weight:700;line-height:1.05;margin:0;text-wrap:balance}
h1{font-size:clamp(34px,6vw,52px);text-transform:uppercase;letter-spacing:.005em}
header.top .lead{margin-top:16px;display:grid;gap:6px;color:var(--on-deep-soft);max-width:72ch;font-size:15.5px}
header.top .lead b{color:var(--on-deep)}
nav.scroll{display:flex;gap:8px;overflow-x:auto;padding:18px 0 4px;margin:0 auto;max-width:960px}
nav.scroll a{flex:none;font:600 13px/1 var(--fb);color:var(--on-deep);text-decoration:none;border:1px solid #ffffff33;border-radius:999px;padding:9px 12px}
nav.scroll a:hover{border-color:var(--red)}
main{padding-block:28px 90px}
section{margin-top:34px}
h2{font-size:clamp(26px,4vw,34px);text-transform:uppercase;padding-top:6px;border-top:3px solid var(--deep);margin-bottom:14px;scroll-margin-top:16px}
:root[data-theme="dark"] h2{border-color:var(--red)}
h3{font-size:20px;margin:24px 0 8px;color:var(--ink)}
p{margin:8px 0;max-width:75ch}
ul,ol{margin:8px 0;padding-left:22px;max-width:78ch}
li{margin:4px 0}
li::marker{color:var(--red)}
b,strong{font-weight:700}
a{color:var(--red-ink)}
blockquote{margin:8px 0;background:var(--card);border-left:4px solid var(--red);border-radius:4px;padding:10px 14px;max-width:78ch;box-shadow:inset 0 0 0 1px var(--line)}
blockquote p{margin:4px 0}
hr{border:0;border-top:1px solid var(--line);margin:28px 0}
.tw{overflow-x:auto;margin:12px 0;background:var(--card);border-radius:6px;box-shadow:inset 0 0 0 1px var(--line)}
table{border-collapse:collapse;width:100%;font-size:14.5px}
th,td{text-align:left;padding:9px 11px;border-bottom:1px solid var(--line);vertical-align:top}
th{background:var(--deep);color:var(--on-deep);font-weight:600}
code{background:var(--tint);padding:1px 5px;border-radius:4px;overflow-wrap:anywhere}
.cta{display:inline-flex;align-items:center;min-height:46px;padding:0 20px;border-radius:999px;background:var(--red);color:#fff;font-weight:700;text-decoration:none;margin:6px 8px 6px 0}
@media(max-width:600px){table{font-size:13px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}.stack td{display:flow-root;border:0;padding:3px 10px;padding-inline-start:9em;text-align:start}.stack td::before{content:attr(data-l);float:inline-start;width:8.5em;margin-inline-start:-8.5em;font-weight:600;color:var(--soft);white-space:normal}.stack td:empty{display:none}}
"""

STACK_JS = """<script>{for(const c of document.querySelectorAll('.stack td')){let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;const h=c.closest('table').querySelector('thead tr');if(h&&h.cells[i])c.dataset.l=h.cells[i].textContent}}</script>"""


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+|[\w./#-]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\*\w])\*(?!\*)(.+?)\*(?!\w)", r"<i>\1</i>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s


def slug(t):
    t = re.sub(r"[^\w\s-]", "", t.lower())
    return re.sub(r"\s+", "-", t.strip())[:40] or "s"


def convert(md, title):
    lines = md.split("\n")
    h1, lead, i = "", [], 0
    # cabecera: # título + párrafos hasta el primer ---
    while i < len(lines) and not lines[i].startswith("# "):
        i += 1
    if i < len(lines):
        h1 = lines[i][2:].strip(); i += 1
    while i < len(lines) and not lines[i].startswith("---") and not lines[i].startswith("## "):
        if lines[i].strip():
            lead.append(inline(lines[i].strip()))
        i += 1
    body, toc, lst, table, quote = [], [], None, [], []
    open_sec = False

    def flush_list():
        nonlocal lst
        if lst:
            body.append(f"<{lst[0]}>" + "".join(f"<li>{x}</li>" for x in lst[1]) + f"</{lst[0]}>")
            lst = None

    def flush_table():
        nonlocal table
        if table:
            rows = [r for r in table if not re.match(r"^\|[\s\-:|]+\|$", r.strip())]
            cells = [[inline(c.strip()) for c in r.strip().strip("|").split("|")] for r in rows]
            cls = ' class="stack"' if len(cells[0]) > 4 else ""
            h = f"<div class=\"tw\"><table{cls}><thead><tr>" + "".join(f"<th>{c}</th>" for c in cells[0]) + "</tr></thead><tbody>"
            h += "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in cells[1:])
            body.append(h + "</tbody></table></div>")
            table = []

    def flush_quote():
        nonlocal quote
        if quote:
            body.append("<blockquote>" + "".join(f"<p>{q}</p>" for q in quote) + "</blockquote>")
            quote = []

    def flush_all():
        flush_list(); flush_table(); flush_quote()

    for raw in lines[i:]:
        line = raw.rstrip()
        s = line.strip()
        if s.startswith("|"):
            flush_list(); flush_quote(); table.append(s); continue
        if s.startswith(">"):
            # cita dentro de una lista: se cierra la lista para que no se pierda
            flush_list(); flush_table(); quote.append(inline(s.lstrip(">").strip())); continue
        if re.match(r"^(\s*)[-*] ", line):
            flush_table(); flush_quote()
            item = inline(re.sub(r"^\s*[-*] ", "", line))
            if lst and lst[0] == "ul":
                lst[1].append(item)
            else:
                flush_list(); lst = ["ul", [item]]
            continue
        if re.match(r"^\s*\d+\. ", line):
            flush_table(); flush_quote()
            item = inline(re.sub(r"^\s*\d+\. ", "", line))
            if lst and lst[0] == "ol":
                lst[1].append(item)
            else:
                flush_list(); lst = ["ol", [item]]
            continue
        flush_all()
        if line.startswith("## "):
            t = line[3:].strip(); sid = slug(t)
            if open_sec:
                body.append("</section>")
            body.append(f'<section id="{sid}"><h2>{inline(t)}</h2>'); open_sec = True
            toc.append((sid, re.sub(r"^\d+\s*·\s*", "", t)))
        elif line.startswith("### "):
            body.append(f"<h3>{inline(line[4:].strip())}</h3>")
        elif s.startswith("---"):
            continue
        elif s.startswith("<"):
            body.append(s)
        elif s:
            body.append(f"<p>{inline(s)}</p>")
    flush_all()
    if open_sec:
        body.append("</section>")
    nav = ""
    if len(toc) > 2:
        nav = '<nav class="scroll" aria-label="Secciones">' + "".join(
            f'<a href="#{a}">{html.escape(t)}</a>' for a, t in toc) + "</nav>"
    who = "Elias Engquist · @eliasengquist_ · sistema"
    lead_html = "".join(f"<p>{x}</p>" for x in lead)
    search = re.sub(r"<[^>]+>", "", " ".join(lead))[:400]
    return f"""<title>{html.escape(title)}</title>
<meta name="claude:search" content="{html.escape(h1 + '. ' + search)}">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Oswald:wght@600;700&family=Inter:wght@400;600;700&display=swap">
<style>{CSS}</style>
<header class="top pad"><div class="in"><p class="who">{who}</p><h1>{inline(h1)}</h1><div class="lead">{lead_html}</div></div>{nav}</header>
<main class="pad"><div class="in">
{chr(10).join(body)}
</div></main>
{STACK_JS}
"""


def main():
    os.makedirs(os.path.join(D, "partes"), exist_ok=True)
    for src, (dst, title) in FUENTES.items():
        p = os.path.join(D, src)
        if not os.path.exists(p):
            print("falta", src); continue
        out = convert(open(p, encoding="utf-8").read(), title)
        open(os.path.join(D, "partes", dst), "w", encoding="utf-8").write(out)
        print("ok", dst)


if __name__ == "__main__":
    main()
