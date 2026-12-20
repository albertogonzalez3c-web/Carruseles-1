#!/usr/bin/env python3
"""Organizador de diciembre de un cliente de la mentoría (calendario + historias + conversaciones + mi día).

Uso (desde la raíz del repo):
    python3 tools/calendario/build_mes.py clientes/<cliente>

Lee:
  <carpeta>/contenido-diciembre.md   (o guiones-semanas-3-5.md para Xavier): las 50 piezas y el orden de stories
  <carpeta>/partes/3-contenido.html, 4-embudo.html, historia.md: palabra clave, nicho, volumen, YouTube, país
  clientes/_maestra/datos.json: enlaces a su sistema (hubUrl) y su CRM (crmUrl)
  <carpeta>/calendario/cfg-extra.json (opcional): todo lo específico que no se puede leer del sistema.
Escribe:
  <carpeta>/calendario/index.html   plantilla tools/calendario/plantilla.html + CFG del cliente
  <carpeta>/calendario/writes-N.json  ≤50 escrituras {"op":"set","collection":…,"doc_id":…,"data":{…}} (items y stories)

cfg-extra.json (todas las claves son opcionales):
  pais "ES"|"MX"|"US"|"PL" · lang "es-ES"|"es-MX"|"en" · corto · cuenta · palabra · lede · h1
  theme {accent, accentText, onAccent, today, xp, xp2, dark:{accent, accentText, onAccent, today}}
  volumen {porDia, min, max}           piezas de feed al día (por defecto 2), y mínimo/máximo de la regla semanal
  youtube {semanal: bool, dia: 0-6, banco: [títulos]}   0 = lunes … 6 = domingo
  grabacion {dias: [0-6, …], notas: {"2": "…"}}          2 días por semana de grabación por lotes
  clase {fecha, titulo, tema}           la clase tipo Loom (por defecto miércoles 16)
  metodo {nombre, pilares: [], fases: [], historia, caso}   para el guion de la clase
  personal [{titulo, gancho, guion, fecha}]                  2–3 piezas opcionales de marca personal
  voz {tema, quien, ayudo, meta}        tokens de las conversaciones genéricas
  variantesExtra {"<id situación>": [{label, msgs: […]}]}   variantes del nicho añadidas a las genéricas
  conv {…}  midia {…}                   sustituyen claves enteras de los textos genéricos
  historias {rotacion: [[día, formato]…], secuencia: [días], stickers: […]}
  pines {"regex": "AAAA-MM-DD"}         fija piezas por título a una fecha
  links [{t, url}] · crmUrl · reglas (texto del pie)
  Flags aditivos (si no están, la salida no cambia):
  enCompleto true      con lang "en": clase, grabación, marca personal, notas, Mi día y UI también en inglés; "hey" como mucho 1 vez
  soloTabs ["conversaciones","midia"]   solo esas pestañas (sin Contenido ni Historias), niveles con XP de Mi día y sin items/stories en la db
  nombre · fila (inicio del nombre en datos.json)   para carpetas cuyo nombre no coincide con su fila (p. ej. landing-*)
  clase {paraQuien, cierre, cta, nota}  (con enCompleto)
  desde "AAAA-MM-DD"   el mes empieza ese día en vez del 7 (cliente que entra a mitad de mes)
  fechaEnCabecera true  cada pieza va al día de su cabecera ("### 01 · Vie 11 · Semana 2 · …"), YouTube incluido
  grabacion {fechas: ["AAAA-MM-DD", …], titulo}   días de grabación exactos y nombre de la tarjeta (p. ej. sesiones de un ciclo que no va por días de la semana)
  Plan sin fechas (flags aditivos; sin ellos, la salida no cambia):
    python3 tools/calendario/build_mes.py clientes/<cliente> clientes/<cliente>/<salida>/cfg-extra.json
    (el 2.º argumento es la ruta del cfg-extra.json; si falta, se lee <carpeta>/calendario/cfg-extra.json como siempre)
  plan {dias: 14, base: "2000-01-03"}   plan de N días sin fechas: "Semana 1 · Días 1–7", "Día 1 · Lunes"… En la UI no sale ninguna fecha,
                       ni mes, ni "hoy": las fechas ISO de base (un lunes ficticio) solo sirven para guardar. Cada pieza va al día de su cabecera
                       ("### 01 · Día 3 · Semana 1 · YAPPING — …"), YouTube incluido; sin reservas, sin festivos, sin clase ni marca personal salvo que el cfg las traiga.
                       historias.secuencia y las notas de grabación van por número de día (notas {"d1": "…"} o por día de la semana "0"–"6").
  fuente "plan-2-semanas.md"   el .md de las piezas, relativo a la carpeta del cliente (por defecto contenido-diciembre.md)
  salida "calendario-2-semanas"  carpeta de salida (index.html y writes-N.json), relativa a la carpeta del cliente
  totales ["yapping", …]   las 4 tarjetas de totales de la cabecera (con plan)
  reemplazos [["texto", "por"], …]   cambios de texto en Conversaciones y Mi día (con plan)
  ui {…}               textos de la interfaz (con plan; se suman a los del plan)
  angulos ["…", …]     la lista de ángulos del desplegable de la ficha (si no está, se sacan de la tabla de piezas como siempre);
                       útil con más de 99 piezas, cuyas filas de tabla no se leen
  registroReglas ["…", "…", "…"]   las 3 reglas del Registro de volumen (si no está, las de siempre según volumen)
"""
import copy, glob, html as H, json, os, re, sys, unicodedata
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import genericos as G  # noqa: E402

FIRST, LAST = date(2026, 12, 7), date(2026, 12, 31)
DAYS = [FIRST + timedelta(n) for n in range((LAST - FIRST).days + 1)]
WEEK_STARTS = [date(2026, 12, 7), date(2026, 12, 14), date(2026, 12, 21), date(2026, 12, 28)]
WEEK_NUM = {2: 0, 3: 1, 4: 2, 5: 3}  # "Semana N" del contenido → índice de semana del calendario
ds = lambda d: d.isoformat()


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def strip_html(path):
    if not os.path.exists(path):
        return ""
    t = open(path, encoding="utf-8").read()
    t = re.sub(r"<style.*?</style>|<script.*?</script>", "", t, flags=re.S)
    t = H.unescape(re.sub(r"<[^>]+>", "\n", t))
    return re.sub(r"\n\s*\n+", "\n", t)


def deep_merge(a, b):
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(a.get(k), dict):
            deep_merge(a[k], v)
        else:
            a[k] = v
    return a


# ------------------------------------------------------------------ formatos
FMT_RULES = [  # (regex sobre el formato en mayúsculas, clave, nombre ES, nombre EN, xp)
    (r"VOZ EN OFF|VOICE", "voz", "Voz en off", "Voice-over", 40),
    (r"CARRUSEL CONEXI|CAROUSEL CONN", "carcon", "Carrusel conexión", "Carousel connection", 35),
    (r"CARRUSEL VALOR|CAROUSEL VAL", "carval", "Carrusel valor", "Carousel value", 35),
    (r"CARRUSEL|CAROUSEL", "carrusel", "Carrusel", "Carousel", 35),
    (r"ROL", "rol", "Rol de entrenador", "Coach role", 40),
    (r"CASO|CASE", "caso", "Caso", "Case", 40),
    (r"YAPPING", "yapping", "Yapping", "Yapping", 30),
    (r"GREEN", "green", "Green screen", "Green screen", 30),
    (r"TENDENCIA|TREND", "tendencia", "Tendencia", "Trend", 25),
    (r"YOUTUBE", "youtube", "YouTube", "YouTube", 80),
    (r"REACCI", "reaccion", "Reacción", "Reaction", 40),
]
COLORS = ["--t1", "--t2", "--t3", "--t4", "--t5", "--t6", "--t7", "--t8", "--t9", "--t10", "--t11", "--t12"]


def fmt_key(fmt, en):
    F = fmt.upper()
    for rx, k, es, enn, xp in FMT_RULES:
        if re.search(rx, F):
            return k, (enn if en else es), xp
    name = re.sub(r"\s*\(.*?\)", "", fmt).strip().capitalize()
    return slug(name)[:14] or "otro", name, 30


# ------------------------------------------------------------------ parseo del contenido
LABELS = [("ángulo", "angle"), ("angle", "angle"), ("mensaje central", "msg"), ("core message", "msg"), ("key message", "msg"),
          ("ganchos", "hooks"), ("hooks", "hooks"), ("gancho", "hooks"), ("hook", "hooks"), ("guion", "script"), ("script", "script"),
          ("cierre", "cta"), ("cta", "cta"), ("close", "cta"), ("pie de post", "caption"), ("caption", "caption"), ("descripción", "caption")]


def unq(s):
    return s.strip().strip('"“”').strip()


def parse_hooks(t):
    t = t.strip()
    if not t:
        return []
    if re.search(r"Portada:|Cover:|Alt\. ?1", t):
        parts = re.split(r"\s+·\s+", t)
        return [unq(re.sub(r"^(Portada|Cover|Alt\.? ?\d+)\s*:\s*", "", p)) for p in parts if p.strip()]
    parts = [p for p in re.split(r"(?:^|\s)\d\.\s+", t) if p.strip()]
    return [unq(p) for p in parts]


def parse_pieces(md, en):
    lines = md.split("\n")
    head_rx = re.compile(r"^#{2,3}\s+(.+?)\s+—\s+(.*)$")
    pieces, cur, field = [], None, None
    table_angle = {}
    for ln in lines:
        m = re.match(r"^\|\s*(\d{1,2})\s*\|(.+)\|\s*$", ln)
        if m:
            cols = [c.strip() for c in m.group(2).split("|")]
            table_angle[int(m.group(1))] = cols[-1]
    seq = 0
    for ln in lines + ["# fin"]:
        h = head_rx.match(ln)
        tm = re.match(r'\s*[\"“](.*)[\"”](.*)$', h.group(2)) if h else None
        if tm:
            pre = h.group(1)
            seq += 1
            parts = [p.strip() for p in pre.split(" · ")]
            num = int(parts[0]) if parts[0].isdigit() else seq
            wk = None
            for p in parts:
                w = re.match(r"(?:Semana|Week|S)\s*(\d)", p)
                if w:
                    wk = int(w.group(1))
            fmt = parts[-1]
            extra = (tm.group(2) or "") + " " + fmt
            follow = bool(re.search(r"apta anuncio|ad-ready", ln, re.I))
            sub_note = ""
            pm = re.search(r"\(([^)]*)\)", fmt)
            if pm and not re.search(r"apta|ad-ready", pm.group(1), re.I):
                sub_note = pm.group(1)
            fmt_clean = re.sub(r"\s*\(.*?\)", "", fmt).strip()
            title = tm.group(1).strip()
            if "[confirmar]" in extra and "[confirmar]" not in title:
                title += " [confirmar]"
            cur = {"num": num, "week": wk, "fmt": fmt_clean, "fmtNote": sub_note, "followAd": follow, "title": title,
                   "fields": {}, "order": [], "dayHint": parts[1] if len(parts) > 2 and not re.match(r"(Semana|Week)", parts[1]) else ""}
            pieces.append(cur)
            field = None
            continue
        if re.match(r"^#{1,3}\s|^---\s*$", ln):
            cur, field = None, None
            continue
        if cur is None:
            continue
        fm = re.match(r"^\*\*(.+?)\*\*\s*:?\s*(.*)$", ln)
        key = None
        if fm:
            lab = fm.group(1).rstrip(":").strip()
            key = next((k for l, k in LABELS if lab.lower().startswith(l)), None)
            if key is None and fm.group(1).endswith(":") and len(lab) < 40 and field != "script":
                key = "x:" + lab
        if key:
            field = key
            cur["fields"].setdefault(key, "")
            cur["fields"][key] += (fm.group(2).lstrip(":").strip() + "\n") if fm.group(2) else ""
            if key not in cur["order"]:
                cur["order"].append(key)
            continue
        if field:
            cur["fields"][field] += ln + "\n"
    for p in pieces:
        for k in p["fields"]:
            p["fields"][k] = p["fields"][k].strip()
        p["tableAngle"] = table_angle.get(p["num"], "")
    return pieces


def parse_stories(md):
    lines = md.split("\n")
    start = None
    for i, ln in enumerate(lines):
        if re.match(r"^##\s+.*(stories|historias|Historias|Stories)", ln) and not re.search(r"Semana|Week", ln):
            start = i
            break
    if start is None:
        return {"intro": [], "blocks": []}
    out, intro, cur = [], [], None
    for ln in lines[start + 1:]:
        if re.match(r"^---\s*$|^#{1,2}\s", ln):
            break
        b = re.match(r"^\*\*(.+?)\*\*\s*(.*)$", ln)
        if b:
            cur = {"t": b.group(1).strip().rstrip(":").rstrip("."), "desc": b.group(2).strip(), "items": []}
            out.append(cur)
            continue
        it = re.match(r"^\s*[-*]\s+(.*)$", ln)
        if it and cur:
            cur["items"].append(it.group(1).strip())
        elif ln.strip() and cur is None:
            intro.append(ln.strip())
        elif ln.strip() and cur:
            cur["desc"] = (cur["desc"] + " " + ln.strip()).strip()
    return {"intro": intro, "blocks": out}


def classify_block(t):
    T = t.lower()
    for rx, k in [(r"secuencia|sequence", "seq"), (r"estados|whatsapp", "wa"), (r"temas por d|por día|by day", "temas"), (r"socios|members", "extra"),
                  (r"mañana|morning", "m"), (r"mediod|midday|noon", "md"), (r"noche|evening|night", "n"), (r"tarde|afternoon", "t")]:
        if re.search(rx, T):
            return k
    return "extra"


def seq_days(text):
    t = re.sub(r"(?<!\w)\d\)\s", " ", text)  # pasos numerados 1) 2) …
    t = re.sub(r"\([^)]*\)", " ", t)
    t = re.sub(r"[\"“][^\"”]*[\"”]", " ", t)
    t = t.replace("**", "")
    lab = list(re.finditer(r"(Fechas[^:.]*|\bDiciembre|\bDecember|Dates[^:.]*):", t))
    if lab:
        t = t[lab[-1].end():]
    first = re.split(r"\.\s+(?=[A-ZÁÉÍÓÚ])", t)[0]
    nums = [int(n) for n in re.findall(r"\b(\d{1,2})\b", first)]
    return sorted({n for n in nums if 1 <= n <= 31})


# ------------------------------------------------------------------ calendario
def holidays_for(pais, en):
    if pais == "PL":
        return {"2026-12-24": ("Wigilia", "Wigilia (Christmas Eve): greetings only, no selling."), "2026-12-25": ("Boże Narodzenie", "Christmas Day: greetings only."),
                "2026-12-26": ("Drugi dzień świąt", "Second day of Christmas: light day."), "2026-12-31": ("Sylwester", "New Year's Eve: greetings only.")}
    if pais in ("MX", "US"):
        h = {"2026-12-12": ("Guadalupe", "Día de la Virgen de Guadalupe: día a día y felicitación, sin venta.")}
        for d in range(16, 24):
            h[f"2026-12-{d:02d}"] = ("Posadas", "Temporada de posadas (16–24): cuenta cómo las llevas, sin venta agresiva.")
        h.update({"2026-12-24": ("Nochebuena", "Nochebuena: solo día a día y felicitación. Sin venta."), "2026-12-25": ("Navidad", "Navidad: felicitación y recalentado. Sin venta."),
                  "2026-12-31": ("Fin de año", "Fin de año: solo felicitación. Sin venta.")})
        return h
    return {"2026-12-08": ("Inmaculada", "Inmaculada Concepción (festivo nacional): se publica lo grabado; historias de día a día."),
            "2026-12-24": ("Nochebuena", "Nochebuena: solo día a día y felicitación. Sin venta."), "2026-12-25": ("Navidad", "Navidad: felicitación. Sin venta."),
            "2026-12-31": ("Nochevieja", "Nochevieja: solo felicitación. Sin venta.")}


DEFAULT_PINS = {r"mi nochebuena|hoy es nochebuena|christmas eve": "2026-12-24", r"recalentado|christmas day": "2026-12-25",
                r"26 de diciembre|compenses el 26|boxing day": "2026-12-26", r"nochevieja|12 uvas|sylwester|new year's eve": "2026-12-31",
                r"pozole del 12": "2026-12-11", r"\bpuente\b|thanksgiving ya pas": "2026-12-07"}


def week_index(d):
    return max(i for i, s in enumerate(WEEK_STARTS) if s <= d)


def distribute(pieces, cap, pins, typeof):
    """Coloca las piezas de feed (sin YouTube) en los días 7–31 respetando la capacidad diaria.
    Las de cada semana 2–5 se quedan en su semana; las de la semana 1 (ya pasada) rellenan los huecos, de antes a después."""
    weeks = {i: [d for d in DAYS if week_index(d) == i] for i in range(4)}
    own = {i: [] for i in range(4)}
    pool = []
    for p in pieces:
        wi = WEEK_NUM.get(p["week"]) if p["week"] else None
        (own[wi] if wi is not None else pool).append(p)
    for i in range(3, 0, -1):  # una semana con más piezas que huecos cede las primeras a la anterior
        over = len(own[i]) - sum(cap[d] for d in weeks[i])
        if over > 0:
            own[i - 1] += own[i][:over]
            own[i] = own[i][over:]
    free = {i: sum(cap[d] for d in weeks[i]) - len(own[i]) for i in range(4)}
    extra = {i: [] for i in range(4)}
    pin_of = lambda p: next((dt for rx, dt in pins.items() if re.search(rx, p["title"], re.I)), None)
    pool = [p for p in pool if pin_of(p)] + [p for p in pool if not pin_of(p)]
    for p in pool:
        pin = pin_of(p)
        wi = week_index(date.fromisoformat(pin)) if pin else next((i for i in range(4) if free[i] > 0), None)
        if wi is None:
            wi = min(range(4), key=lambda i: free[i] / max(1, len(weeks[i])) * -1)
        extra[wi].append(p)
        free[wi] -= 1
    placed = {d: [] for d in DAYS}
    warnings = []
    for i in range(4):
        n, k = len(own[i]), len(extra[i])
        merged, a, b = [], 0, 0
        for pos in range(n + k):  # intercala las de la semana 1 de forma uniforme, empezando por ellas
            if b < k and (a >= n or (b + 0.5) / k <= (pos + 0.5) / (n + k) + 1e-9):
                merged.append(extra[i][b]); b += 1
            else:
                merged.append(own[i][a]); a += 1
        queue = []
        for p in merged:
            pin = next((dt for rx, dt in pins.items() if re.search(rx, p["title"], re.I)), None)
            if pin and date.fromisoformat(pin) in weeks[i]:
                placed[date.fromisoformat(pin)].append(p)
            else:
                queue.append(p)
        for d in weeks[i]:
            while len(placed[d]) < cap[d] and queue:
                used = {typeof(x) for x in placed[d]}
                j = next((j for j, x in enumerate(queue[:4]) if typeof(x) not in used), 0)
                placed[d].append(queue.pop(j))
        while queue:  # más piezas que huecos: al día más vacío de la semana
            d = min(weeks[i], key=lambda d: len(placed[d]) - cap[d])
            placed[d].append(queue.pop(0))
            warnings.append(f"semana {i + 2}: {d} con {len(placed[d])} piezas (más que el volumen diario)")
    return placed, warnings


# ------------------------------------------------------------------ textos
def compose_script(p, tname, en):
    f = p["fields"]
    L = (lambda es, e: e if en else es)
    hooks = parse_hooks(f.get("hooks", ""))
    out = [f"{L('FORMATO', 'FORMAT')}: {tname}{(' · ' + p['fmtNote']) if p['fmtNote'] else ''}{L(' · apta anuncio', ' · ad-ready') if p['followAd'] else ''}"]
    if f.get("angle"):
        out.append(f"{L('ÁNGULO', 'ANGLE')}: {f['angle']}")
    if f.get("msg"):
        out.append(f"{L('MENSAJE CENTRAL', 'CORE MESSAGE')}: {f['msg']}")
    if hooks:
        out += ["", f"{L('GANCHO', 'HOOK')}: \"{hooks[0]}\""]
        if len(hooks) > 1:
            out += ["", L("GANCHOS ALTERNATIVOS (reels de prueba):", "ALTERNATIVE HOOKS (trial reels):")] + [f"{k}. \"{h}\"" for k, h in enumerate(hooks[1:], 1)]
    if f.get("script"):
        out += ["", L("GUION:", "SCRIPT:"), re.sub(r"^>\s?", "", f["script"], flags=re.M)]
    if f.get("cta"):
        out += ["", f"{L('CIERRE / CTA', 'CLOSE / CTA')}: {f['cta']}"]
    if f.get("caption"):
        out += ["", f"{L('PIE DE POST', 'CAPTION')}: {f['caption']}"]
    for k in p["order"]:
        if k.startswith("x:"):
            out += ["", f"{k[2:].upper()}: {f[k]}"]
    return "\n".join(out).strip(), hooks


TOFU_T = ("voz", "green", "tendencia", "youtube", "reserva", "personal")
def funnel_of(cta, palabra, typ):
    """TOFU: el cierre pide seguir. BOFU: pide la palabra clave (salvo carruseles, que la llevan en la última slide: MOFU).
    Sin señal clara: por formato (voz en off, green screen y tendencias, TOFU; rol, casos y carruseles, MOFU)."""
    c = (cta or "").lower()
    if re.search(r"s[ií]gueme|\bsigue\b|follow", c):
        return "tofu"
    if palabra and re.search(r"\b" + re.escape(palabra.lower()) + r"\b", c):
        return "mofu" if typ.startswith("car") else "bofu"
    return "tofu" if typ in TOFU_T else "mofu"


def check_style(msgs, where):
    """Reglas de Alberto para los mensajes: minúsculas, sin ¿ ¡, sin emoticonos, 'oye' como mucho 1 vez."""
    errs = []
    oye = 0
    for m in msgs:
        if re.search(r"[A-ZÁÉÍÓÚÑ]", m):
            errs.append(f"{where}: mayúscula en «{m}»")
        if re.search(r"[¿¡]", m):
            errs.append(f"{where}: signo de apertura en «{m}»")
        if re.search(r"[\U0001F000-\U0001FFFF☀-➿]", m):
            errs.append(f"{where}: emoticono en «{m}»")
        oye += len(re.findall(r"\boye\b", m))
    if oye > 1:
        errs.append(f"{where}: 'oye' {oye} veces")
    return errs


def theme_css(t):
    if not t:
        return None
    d = t.get("dark", {})
    light = f":root {{ --gold: {t['accent']}; --gold-text: {t['accentText']}; --on-gold: {t['onAccent']}; --today: {t['today']}; --xp-accent: {t.get('xp', t['accent'])}; --xp-accent2: {t.get('xp2', t['accent'])}; }}"
    dk = f"--gold: {d.get('accent', t['accent'])}; --gold-text: {d.get('accentText', t['accent'])}; --on-gold: {d.get('onAccent', t['onAccent'])}; --today: {d.get('today', '#222')};"
    return f"{light}\n@media (prefers-color-scheme: dark) {{ :root:not([data-theme=\"light\"]) {{ {dk} }} }}\n:root[data-theme=\"dark\"] {{ {dk} }}"


def solo_patch(out):
    """CFG.soloTabs: deja solo las pestañas pedidas. Se aplica sobre la salida (la plantilla no cambia para el resto)."""
    subs = [
        ('const SECTIONS = [["contenido", T("Contenido")], ["historias", T("Historias")], ["conversaciones", T("Conversaciones")], ["midia", T("Mi día")]];',
         'const SECTIONS = [["contenido", T("Contenido")], ["historias", T("Historias")], ["conversaciones", T("Conversaciones")], ["midia", T("Mi día")]]'
         '.filter(s => !Array.isArray(CFG.soloTabs) || CFG.soloTabs.includes(s[0]));'),
        ('return SECTIONS.some(s => s[0] === h) ? h : "contenido"; };', 'return SECTIONS.some(s => s[0] === h) ? h : SECTIONS[0][0]; };'),
        ('          el("li", {}, feedTypes.map(([, t]) => `${t.name} ${t.xp}`).join(" · ") + " XP"),\n'
         '          TYPES.grabacion ? el("li", {}, `${TYPES.grabacion.name}: ${TYPES.grabacion.xp} XP`) : null,\n'
         '          el("li", {}, `${T("Historias")}: ${CFG.storyXP} XP ${T("por bloque")}, +${CFG.storyBonus} XP ${T("si haces los 3 del día")}`),\n', ''),
        ('<div class="wrap">\n  <header>', '<style>#contentHead, #legend { display: none !important; }</style>\n<div class="wrap">\n  <header>'),
    ]
    for a, b in subs:
        assert out.count(a) == 1, "soloTabs: la plantilla ha cambiado, revisa solo_patch: " + a[:60]
        out = out.replace(a, b)
    return out


def plan_patch(out):
    """CFG.plan: organizador sin fechas. "Día N · Lunes" en vez de fechas, sin "hoy" ligado a la fecha real y con selector de día
    en la ficha. Se aplica sobre la salida (la plantilla no cambia para el resto)."""
    subs = [
        ('const MON = MONTHS[Number(MONTH.slice(5)) - 1];',
         'const MON = MONTHS[Number(MONTH.slice(5)) - 1];\n'
         'const DOWL = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"];\n'
         'const dayN = d => Math.round((parse(d) - parse(FIRST)) / 864e5) + 1;'),
        ('const todayIso = iso(new Date());', 'const todayIso = "";'),
        ('const clampDay = d => d < FIRST ? FIRST : d > LAST ? LAST : d;',
         'const clampDay = d => !d ? planCur() : d < FIRST ? FIRST : d > LAST ? LAST : d;\n'
         '/* Sin fechas: el "día en curso" es el primer día de Mi día sin cumplir. */\n'
         'function planCur() { return allDays.find(k => !cumplido(dayDoc(k))) || LAST; }'),
        ('const dayLabel = d => { const dd = parse(d); return `${DOW[(dd.getDay()+6)%7]} ${dd.getDate()} ${MON}`; };',
         'const dayLabel = d => `${T("Día")} ${dayN(d)} · ${DOWL[(parse(d).getDay()+6)%7]}`;'),
        ('el("div", { class: "dn" }, String(dd.getDate()), d === todayIso',
         'el("div", { class: "dn" }, `${T("Día")} ${dayN(d)}`, d === todayIso'),
        ('String(parse(k).getDate())', 'String(dayN(k))'),
        ('field("f-date", T("Fecha"), el("input", { id: "f-date", type: "date", min: FIRST, max: LAST, value: draft.date, disabled: ro, onchange: bind("date") }))',
         'field("f-date", T("Fecha"), el("select", { id: "f-date", disabled: ro, onchange: bind("date") }, allDays.map(k => el("option", { value: k, selected: draft.date === k }, dayLabel(k)))))'),
        ('"aria-label": `${T("Historias")} ${full} ${date}`', '"aria-label": `${T("Historias")} ${full} ${dayLabel(date)}`'),
        ('"aria-label": `${T("Historias")} ${label} ${d}`', '"aria-label": `${T("Historias")} ${label} ${dayLabel(d)}`'),
    ]
    for a, b in subs:
        assert out.count(a) == 1, "plan: la plantilla ha cambiado, revisa plan_patch: " + a[:60]
        out = out.replace(a, b)
    return out


# ------------------------------------------------------------------ principal
def main(folder, cfg_path=None):
    global FIRST, DAYS, LAST, WEEK_STARTS, WEEK_NUM
    folder = folder.rstrip("/")
    cid = os.path.basename(folder)
    extra_path = cfg_path or os.path.join(folder, "calendario", "cfg-extra.json")
    X = json.load(open(extra_path, encoding="utf-8")) if os.path.exists(extra_path) else {}
    plan = X.get("plan")  # flag: plan de N días sin fechas (Día 1 = lunes de la semana 1)
    if plan:
        FIRST = date.fromisoformat(plan.get("base", "2000-01-03"))
        LAST = FIRST + timedelta(int(plan.get("dias", 14)) - 1)
        DAYS = [FIRST + timedelta(n) for n in range((LAST - FIRST).days + 1)]
        WEEK_STARTS = [FIRST + timedelta(7 * i) for i in range((len(DAYS) + 6) // 7)]
        WEEK_NUM = {i + 1: i for i in range(len(WEEK_STARTS))}
    dia = lambda d: (d - FIRST).days + 1
    if X.get("desde"):  # flag: el mes empieza más tarde (sin él, FIRST sigue en el 7)
        FIRST = date.fromisoformat(X["desde"])
        DAYS = [FIRST + timedelta(n) for n in range((LAST - FIRST).days + 1)]
    solo = X.get("soloTabs")  # flag: solo Conversaciones / Mi día (no se leen ni se cargan piezas)
    md_path = os.path.join(folder, X["fuente"]) if X.get("fuente") else os.path.join(folder, "contenido-diciembre.md")
    if not os.path.exists(md_path):
        md_path = os.path.join(folder, "guiones-semanas-3-5.md")
    md = "" if solo else open(md_path, encoding="utf-8").read()
    sistema = strip_html(os.path.join(folder, "partes", "3-contenido.html"))
    embudo = strip_html(os.path.join(folder, "partes", "4-embudo.html"))
    historia = open(os.path.join(folder, "historia.md"), encoding="utf-8").read() if os.path.exists(os.path.join(folder, "historia.md")) else ""
    allsys = sistema + "\n" + embudo

    en = X.get("lang", "").startswith("en") or bool(re.search(r"^### 01 · Week", md, re.M))
    pais = X.get("pais") or ("PL" if re.search(r"Pol(and|ska|onia)", historia) else "MX" if re.search(r"🇲🇽|USD|latin", allsys + historia, re.I) else "ES")
    lang = X.get("lang") or ("en" if en else "es-MX" if pais in ("MX", "US") else "es-ES")
    mx = lang == "es-MX"
    E = en and bool(X.get("enCompleto"))  # flag: todo en inglés (clase, grabación, notas, Mi día, UI)

    # Datos del sistema
    dpath = os.path.join(os.path.dirname(folder), "_maestra", "datos.json")
    if not os.path.exists(dpath):  # carpetas fuera de clientes/ (landing-*)
        dpath = os.path.join(HERE, "..", "..", "clientes", "_maestra", "datos.json")
    datos = json.load(open(dpath, encoding="utf-8"))
    datos = datos.get("clientes", []) if isinstance(datos, dict) else datos
    row = next((r for r in datos if slug(r["n"]).startswith(cid)), {})
    if X.get("fila"):
        row = next((r for r in datos if r["n"].startswith(X["fila"])), row)
    nombre = re.sub(r"\s*\(.*\)", "", row.get("n", cid.replace("-", " ").title()))
    nombre = X.get("nombre", nombre)
    corto = X.get("corto", nombre.split()[0])
    pm = re.search(r"[Pp]alabra(?: clave)?:?\s*\n?\s*([A-ZÁÉÍÓÚÑ]{3,})", allsys) or re.search(r"(?:keyword|Keyword):?\s*\n?\s*([A-Z]{3,})", allsys)
    palabra = X.get("palabra") or (pm.group(1) if pm else "")
    if not palabra:  # la palabra que más se pide en los cierres del contenido
        cands = re.findall(r"(?:[Ee]scr[ií]be(?:me|nos)|[Rr]esp[óo]nde(?:me)?|[Mm]essage me|DM me|[Ww]rite me)\s+[\"“]?([A-ZÁÉÍÓÚÑ]{3,})\b", md)
        palabra = max(set(cands), key=cands.count) if cands else "[PALABRA]"
    nm = re.search(r"Tu nicho en una frase[^\n]*\n([^\n]+)", embudo) or re.search(r"Tu nicho en una frase[^\n]*\n([^\n]+)", sistema)
    nicho = nm.group(1).strip() if nm else ""
    vol = {"porDia": 2, "min": 1, "max": 3}
    vm = re.search(r"(\d)\s+piezas al día", sistema)
    if vm:
        vol["porDia"] = int(vm.group(1))
    vol.update(X.get("volumen", {}))
    yt_cfg = {"semanal": bool(re.search(r"YouTube[^\n]*\n?[^\n]*1 v[ií]deo a la semana", sistema)) and not re.search(r"YouTube\s*·\s*desde el mes 2", sistema), "dia": 6, "banco": []}
    yt_cfg.update(X.get("youtube", {}))
    grab_cfg = {"dias": [0, 3], "notas": {}}
    grab_cfg.update(X.get("grabacion", {}))
    crm_url = X.get("crmUrl", row.get("crmUrl", ""))
    links = X.get("links") or [l for l in [{"t": "Mi sistema" if not en else "My system", "url": row.get("hubUrl", "")}, {"t": "Mi CRM" if not en else "My CRM", "url": crm_url},
                                          {"t": "Reporte diario" if not en else "Daily report", "url": row.get("repUrl", "")}] if l["url"]]

    # Piezas
    pieces = parse_pieces(md, en)
    if len(pieces) < 40 and not solo and not plan:
        print(f"AVISO: solo {len(pieces)} piezas leídas en {md_path}")
    TYPES, colors = {}, iter(COLORS)
    for p in pieces:
        k, name, xp = fmt_key(p["fmt"], en)
        p["type"] = k
        if k not in TYPES:
            TYPES[k] = {"name": name, "c": next(colors, "--t12"), "xp": xp}
    extra_types = {"youtube": ("YouTube", 80), "clase": ("Clase (Loom)" if not en else "Class (Loom)", 80), "personal": ("Marca personal" if not en else "Personal brand", 25),
                   "reserva": ("Reserva" if not en else "Backup", 20)}
    for k, (n, xp) in extra_types.items():
        if plan and (k == "reserva" or (k == "clase" and not X.get("clase")) or (k == "personal" and not X.get("personal"))):
            continue
        if k not in TYPES:
            TYPES[k] = {"name": n, "c": next(colors, "--t12"), "xp": xp}
    TYPES["grabacion"] = {"name": "Grabación" if not en else "Recording", "c": "--t-grab", "xp": 50}

    hol = {} if plan else {k: v for k, v in holidays_for(pais, en).items()}
    hol_cfg = {k: {"short": v[0], "long": v[1]} for k, v in hol.items()}

    # Reparto
    cap = {d: vol["porDia"] for d in DAYS}
    for k, v in X.get("capacidad", {}).items():
        cap[date.fromisoformat(k)] = v
    pins = dict(DEFAULT_PINS)
    pins.update(X.get("pines", {}))
    head_date = {}
    if X.get("fechaEnCabecera"):  # flag: el día de la cabecera manda
        pins = {}
        for p in pieces:
            dm = re.search(r"\b(\d{1,2})\b", p["dayHint"] or "")
            if dm:
                dt = date(FIRST.year, 12, int(dm.group(1)))
                head_date[p["num"]] = dt
                pins["^" + re.escape(p["title"]) + "$"] = ds(dt)
    feed = [p for p in pieces if p["type"] != "youtube"]
    ytp = [p for p in pieces if p["type"] == "youtube"]
    if plan:  # cada pieza a su "Día N" de la cabecera
        placed, warns = {d: [] for d in DAYS}, []
        for p in pieces:
            dm = re.search(r"D[ií]a\s*(\d+)", p["dayHint"] or "")
            if dm and 1 <= int(dm.group(1)) <= len(DAYS):
                head_date[p["num"]] = FIRST + timedelta(int(dm.group(1)) - 1)
            else:
                warns.append(f"pieza {p['num']} sin «Día N» en la cabecera: va al día más vacío")
                head_date[p["num"]] = min(DAYS, key=lambda d: len(placed[d]))
            if p["type"] != "youtube":
                placed[head_date[p["num"]]].append(p)
    else:
        placed, warns = distribute(feed, cap, pins, lambda x: x["type"])

    items = {}
    def add(doc_id, data):
        items[doc_id] = data

    num_w = max(2, len(str(max([p["num"] for p in pieces] or [50]))))
    by_num = {}
    for d in DAYS:
        for slot, p in enumerate(placed[d]):
            tname = TYPES[p["type"]]["name"]
            script, hooks = compose_script(p, tname, en)
            cta = unq(p["fields"].get("cta", "").split("\n")[0])
            angle = p["tableAngle"] or (p["fields"].get("angle", "").split(".")[0][:60])
            data = {"date": ds(d), "type": p["type"], "angle": angle, "sub": str(p["num"]).zfill(num_w), "title": p["title"],
                    "hook": hooks[0] if hooks else "", "script": script, "cta": cta,
                    "notes": ((f"Semana original: {p['week']}. " if not en else f"Original week: {p['week']}. ") if p["week"] == 1 and not plan else "") + (f"{p['dayHint']}. " if p["dayHint"] and not plan else "") + (("Test the alternative hooks as trial reels." if E else "Pon a prueba los ganchos alternativos como reels de prueba.") if p["type"] == "voz" else ""),
                    "status": "guion", "funnel": funnel_of(cta, palabra, p["type"]), "followAd": p["followAd"], "trial": p["type"] == "voz" and len(hooks) > 1,
                    "result": "", "slot": slot}
            data["notes"] = data["notes"].strip()
            doc = f"{ds(d)}-{data['sub']}"
            add(doc, data)
            by_num[p["num"]] = (doc, data)
    # Huecos → reserva (sin inventar guiones)
    rk = 0
    trial_src = [v for v in by_num.values() if v[1]["type"] in ("voz", "yapping") and "ALTERNATIV" in v[1]["script"]]
    for d in ([] if plan else DAYS):
        for slot in range(len(placed[d]), cap[d]):
            rk += 1
            prev = [v for v in trial_src if v[1]["date"] < ds(d)] or trial_src
            src = prev[-(rk % len(prev)) - 1] if prev else None
            if rk % 2 == 1 and src:
                t = (f"Reserva · trial reel de la pieza {src[1]['sub']} con otro gancho" if not en else f"Backup · trial reel of piece {src[1]['sub']} with another hook")
                sc = (f"RESERVA (no es una pieza nueva).\nSube como reel de prueba la pieza {src[1]['sub']} («{src[1]['title']}») con uno de sus ganchos alternativos. El guion está en su ficha.\nSi esta semana ya hay un formato que ha funcionado mejor, repite ese formato en su lugar."
                      if not en else f"BACKUP (not a new piece).\nPost piece {src[1]['sub']} (\"{src[1]['title']}\") as a trial reel with one of its alternative hooks.")
            else:
                t = "Reserva · repetir el formato ganador de la semana" if not en else "Backup · repeat this week's winning format"
                sc = ("RESERVA (no es una pieza nueva).\nMira qué pieza de esta semana ha traído más seguidores, guardados o mensajes y repite ese formato con otro ángulo del mes. Si no lo tienes claro, sube como reel de prueba la última voz en off con otro gancho."
                      if not en else "BACKUP (not a new piece).\nRepeat the format that brought the most followers, saves or DMs this week, with another angle of the month.")
            add(f"{ds(d)}-reserva-{rk}", {"date": ds(d), "type": "reserva", "angle": "", "sub": "", "title": t, "hook": "", "script": sc, "cta": "", "notes": "", "status": "idea", "funnel": "tofu", "followAd": False, "trial": True, "result": "", "slot": slot})

    # YouTube
    yday = yt_cfg["dia"]
    def yt_date(i):
        days = [d for d in DAYS if week_index(d) == i]
        cand = [d for d in days if d.weekday() == yday and ds(d) not in ("2026-12-24", "2026-12-25", "2026-12-31")]
        return cand[0] if cand else days[min(1, len(days) - 1)]
    if ytp:
        for k, p in enumerate(ytp):
            d = head_date.get(p["num"]) or yt_date(min(k, 3))
            script, hooks = compose_script(p, "YouTube", en)
            cta = unq(p["fields"].get("cta", "").split("\n")[0])
            sub = str(p["num"]).zfill(num_w)
            add(f"{ds(d)}-{sub}", {"date": ds(d), "type": "youtube", "angle": p["tableAngle"], "sub": sub, "title": p["title"], "hook": hooks[0] if hooks else "", "script": script, "cta": cta,
                                   "notes": (yt_cfg.get("nota", "") if plan else "De cada vídeo salen 3–4 reels." if not en else "Cut 3–4 reels from each video."), "status": "guion", "funnel": "tofu", "followAd": False, "trial": False, "result": "", "slot": 9})
    elif yt_cfg["semanal"]:
        for i in range(4):
            d = yt_date(i)
            banco = yt_cfg.get("banco") or []
            t = banco[i] if i < len(banco) else ("[title from your system's YouTube bank]" if E else "[título del banco de YouTube de tu sistema]")
            add(f"{ds(d)}-yt-{i + 1}", {"date": ds(d), "type": "youtube", "angle": "", "sub": "", "title": (f"YouTube backup · {t}" if E else f"Reserva YouTube · {t}"), "hook": "", "script": ("YOUTUBE BACKUP (no script yet).\nTitle from your system's bank. Ask Claude for the script with your system's structure (30 s hook, who you are, 3 points, CTA halfway and at the end)." if E else "RESERVA YOUTUBE (sin guion todavía).\nTítulo del banco de tu sistema. Pídele el guion a Claude con la estructura de tu sistema (gancho 30 s, quién eres, 3 puntos, CTA a mitad y al final)."),
                                         "cta": "", "notes": "", "status": "idea", "funnel": "tofu", "followAd": False, "trial": False, "result": "", "slot": 9})

    # Clase tipo Loom (semana 14–20)
    met = X.get("metodo", {})
    cl = X.get("clase", {})
    cdate = cl.get("fecha", "2026-12-16")
    mname = met.get("nombre", "[nombre de tu método]")
    pil = met.get("pilares") or ["[pilar 1]", "[pilar 2]", "[pilar 3]"]
    fas = met.get("fases") or []
    ctitle = cl.get("titulo", f"Clase: cómo funciona el {mname}" if not en else f"Class: how {mname} works")
    cscript = "\n".join([
        "CLASE TIPO LOOM · 10–15 minutos · Pantalla (diapositivas o pizarra) + tu cara en la esquina." if not en else "LOOM-STYLE CLASS · 10–15 minutes · Screen + your face in the corner.",
        f"TEMA: {cl.get('tema', 'tu método explicado de principio a fin')}",
        "PARA QUÉ: se la mandas a quien te escribe antes de la consulta, la fijas en historias destacadas y la usas en WhatsApp.",
        "",
        "0:00–1:00 · GANCHO Y PARA QUIÉN",
        f"\"Si eres {nicho[:1].lower() + nicho[1:] if nicho else '[tu cliente ideal]'}, en estos minutos te explico cómo trabajo y por qué funciona.\"",
        "",
        "1:00–3:00 · QUIÉN SOY",
        met.get("historia", "[tu historia en 3 frases: de dónde vienes, qué te pasó, por qué haces esto]"),
        "",
        "3:00–5:00 · EL ERROR QUE VEO SIEMPRE",
        met.get("error", "[lo que hace casi todo el que te escribe antes de llegar a ti y por qué no funciona]"),
        "",
        f"5:00–11:00 · EL {mname.upper()} EN 3 PILARES",
        *[f"{k}. {x}" for k, x in enumerate(pil, 1)],
        *(["", "LAS FASES:"] + [f"- {f}" for f in fas] if fas else []),
        "Para cada pilar: qué es, por qué (tu historia) y un ejemplo real sin datos.",
        "",
        "11:00–13:00 · UN CASO",
        met.get("caso", "[un caso real con permiso: cómo llegó, qué hicisteis, qué cambió. Si no hay permiso, no hay caso]"),
        "",
        "13:00–15:00 · CIERRE Y PROPUESTA",
        f"\"Si quieres que vea tu caso, hacemos una consulta. Es gratuita: sales con lo que tienes que hacer, y si tiene sentido y ves que necesitas guía y no solo información, ahí te hago una propuesta. Escríbeme {palabra} por Instagram.\"",
        "",
        "GRÁBALA en un bloque de 1 hora: 25 min preparar diapositivas con Claude, 10 de descanso, 25 grabar del tirón. No la repitas mil veces.",
    ])
    ccta = f"Escríbeme {palabra} y vemos tu caso en una consulta gratuita."
    cnotes = "No cuenta como pieza del feed. Úsala en conversaciones (antes de la consulta) y en WhatsApp."
    if E:
        quien_en = cl.get("paraQuien") or "[your ideal client]"
        cscript = "\n".join([
            "LOOM-STYLE CLASS · 10–15 minutes · Screen (slides or whiteboard) + your face in the corner.",
            f"TOPIC: {cl.get('tema', 'your method explained from start to finish')}",
            "WHAT IT'S FOR: send it to people who message you before the consultation, pin it in your story highlights and use it on WhatsApp.",
            *([cl["nota"]] if cl.get("nota") else []),
            "",
            "0:00–1:00 · HOOK AND WHO IT'S FOR",
            f"\"If you're {quien_en}, in the next few minutes I'll show you how I work and why it works.\"",
            "",
            "1:00–3:00 · WHO I AM",
            met.get("historia", "[your story in 3 sentences: where you come from, what happened to you, why you do this]"),
            "",
            "3:00–5:00 · THE MISTAKE I SEE ALL THE TIME",
            met.get("error", "[what almost everyone who messages you has done before and why it doesn't work]"),
            "",
            f"5:00–11:00 · {mname.upper()} IN 3 PILLARS",
            *[f"{k}. {x}" for k, x in enumerate(pil, 1)],
            *(["", "THE PHASES:"] + [f"- {f}" for f in fas] if fas else []),
            "For each pillar: what it is, why (your story) and a real example with no personal data.",
            "",
            "11:00–13:00 · ONE CASE",
            met.get("caso", "[a real case with written permission: how they came in, what you did, what changed. No permission, no case]"),
            "",
            "13:00–15:00 · CLOSE AND PROPOSAL",
            cl.get("cierre") or f"\"If you want me to look at your case, let's do a consultation. It's free: you leave knowing what to do, and if it makes sense and you see you need guidance and not just information, then I'll make you a proposal. Message me {palabra} on Instagram.\"",
            "",
            "RECORD IT in one 1-hour block: 25 min preparing the slides with Claude, 10 off, 25 recording in one go. Don't redo it a hundred times.",
        ])
        ccta = cl.get("cta") or f"Message me {palabra} and we'll look at your case in a free consultation."
        cnotes = "Doesn't count as a feed piece. Use it in conversations (before the consultation) and on WhatsApp."
    if not plan or X.get("clase"):
      add(f"{cdate}-clase", {"date": cdate, "type": "clase", "angle": "Method" if E else "Método", "sub": "", "title": ctitle, "hook": "", "script": cscript,
                          "cta": ccta, "notes": cnotes,
                          "status": "idea", "funnel": "bofu", "followAd": False, "trial": False, "result": "", "slot": 8})

    # Marca personal (opcionales)
    pers = X.get("personal") or [
        {"titulo": "Un día conmigo", "gancho": "Así es un día normal mío, sin filtros.", "guion": "Clips de tu día real (despertar, entreno, trabajo con clientes, comida, cierre). Texto: [lo que haces en cada momento]. Final: \"esto es lo que hay detrás\".", "fecha": "2026-12-12"},
        {"titulo": "Por qué hago esto", "gancho": "[la frase de tu historia que más te representa]", "guion": "A cámara, 30–45 s: de dónde vienes, el momento que te cambió, por qué ayudas a quien ayudas. Solo lo que quieras contar.", "fecha": "2026-12-19"},
        {"titulo": "Lo que no se ve de mi trabajo", "gancho": "Lo que no se ve de ser [tu profesión].", "guion": "Clips: revisando check-ins (datos tapados), preparando planes, respondiendo mensajes. Texto final: \"cada persona, revisada a mano\".", "fecha": "2026-12-27"},
    ]
    if E and not X.get("personal"):
        pers = [
            {"titulo": "A day with me", "gancho": "This is a normal day of mine, no filters.", "guion": "Clips of your real day (waking up, training, client work, food, wind-down). Text: [what you do at each moment]. End: \"this is what's behind it\".", "fecha": "2026-12-12"},
            {"titulo": "Why I do this", "gancho": "[the line from your story that represents you most]", "guion": "To camera, 30–45 s: where you come from, the moment that changed you, why you help who you help. Only what you want to tell.", "fecha": "2026-12-19"},
            {"titulo": "What nobody sees about my work", "gancho": "What nobody sees about being [your profession].", "guion": "Clips: reviewing check-ins (data covered), preparing plans, answering messages. Final text: \"every person, reviewed by hand\".", "fecha": "2026-12-27"},
        ]
    for k, pp in enumerate([] if plan and not X.get("personal") else pers, 1):
        add(f"{pp['fecha']}-personal-{k}", {"date": pp["fecha"], "type": "personal", "angle": "Personal brand" if E else "Marca personal", "sub": "", "title": pp["titulo"], "hook": pp.get("gancho", ""),
                                           "script": (f"OPTIONAL · PERSONAL BRAND (to connect; doesn't count towards volume).\n\nHOOK: \"{pp.get('gancho', '')}\"\n\n{pp.get('guion', '')}" if E else f"OPCIONAL · MARCA PERSONAL (para conectar; no cuenta en el volumen).\n\nGANCHO: \"{pp.get('gancho', '')}\"\n\n{pp.get('guion', '')}"),
                                           "cta": pp.get("cta", ""), "notes": "Optional. If you're short on time, it stays out." if E else "Opcional. Si vas justo, se queda fuera.", "status": "idea", "funnel": "tofu", "followAd": False, "trial": False, "result": "", "slot": 7, "optional": True})

    # Grabación por lotes
    HOLS = ("2026-12-24", "2026-12-25", "2026-12-31")
    base = sorted(d for d in DAYS if d.weekday() in grab_cfg["dias"])
    if grab_cfg.get("fechas"):  # flag: días exactos
        base = sorted(date.fromisoformat(x) for x in grab_cfg["fechas"])
    gdays = []
    for d in base:  # un día de grabación que cae en festivo pasa al día anterior, salvo que ya se grabe la víspera
        if ds(d) in HOLS:
            d = d - timedelta(1)
            if ds(d) in HOLS or (gdays and (d - gdays[-1]).days <= 1):
                continue
        gdays.append(d)
    if not gdays or gdays[0] != FIRST:
        gdays.insert(0, FIRST)  # arranque del mes: lo que se publica antes de la primera sesión
    feed_by_day = lambda d: [v for v in items.values() if v["date"] == ds(d) and v["type"] not in ("grabacion", "clase")]
    for k, g in enumerate(gdays):
        nxt = gdays[k + 1] if k + 1 < len(gdays) else LAST + timedelta(1)
        cover = [d for d in DAYS if g <= d < nxt]
        lines = []
        for d in cover:
            for v in sorted(feed_by_day(d), key=lambda v: v.get("slot", 0)):
                if v["type"] == "reserva":
                    continue
                lines.append(f"- {('Día ' + str(dia(d))) if plan else d.day} · {v['sub'] + ' ' if v['sub'] else ''}{TYPES[v['type']]['name']}: {v['title']}{((' (optional)' if E else ' (opcional)')) if v.get('optional') else ''}")
        if k == 0 and ds(g) <= "2026-12-16" <= ds(nxt):
            pass
        clase_here = any(g <= date.fromisoformat(cdate) < nxt for _ in [0])
        nota = grab_cfg.get("notas", {}).get(str(g.weekday()), "")
        rng = f"{cover[0].day}–{cover[-1].day}" if len(cover) > 1 else str(cover[0].day)
        if plan:
            nota = grab_cfg.get("notas", {}).get(f"d{dia(g)}", nota)
            rng = f"{dia(cover[0])}–{dia(cover[-1])}" if len(cover) > 1 else str(dia(cover[0]))
        notes = "\n".join(filter(None, [nota, ((f"Piezas de los días {rng}:" if len(cover) > 1 else f"Piezas del día {rng}:") if plan else f"Piezas del {rng} de diciembre:" if not en else f"Pieces for Dec {rng}:") , *lines,
                                         (("+ The Loom-style class (separate block)." if E else "+ La clase tipo Loom (bloque aparte).") if clase_here else ""),
                                         *(["Carousels aren't filmed: build them in Canva from their script.", "Log in the Volume log how long recording and editing took."] if E else
                                           ["Los carruseles no se graban: se montan en Canva con su guion.", "Apunta en el Registro de volumen cuánto tardas en grabar y en editar."])]))
        add(f"{ds(g)}-grabacion", {"date": ds(g), "type": "grabacion", "angle": "", "title": (f"{grab_cfg.get('titulo', 'Grabación por lotes')} · {'días' if len(cover) > 1 else 'día'} {rng}" if plan else f"{grab_cfg.get('titulo', 'Grabación por lotes')} · {rng} dic" if not en else f"Batch recording · Dec {rng}"),
                                  "notes": notes, "status": "idea"})

    # Historias
    S = copy.deepcopy(G.STORIES_EN if en else G.STORIES_ES)
    st = parse_stories(md)
    kinds = {"m": [], "md": [], "t": [], "n": []}
    seq_txt, wa_txt, guide, extra_par = "", "", [], []
    for b in st["blocks"]:
        k = classify_block(b["t"])
        if k in kinds:
            kinds[k] += b["items"] or ([b["desc"]] if b["desc"] else [])
            guide.append({"t": b["t"] + (" · " + b["desc"] if b["desc"] and b["items"] else ""), "items": b["items"] or [b["desc"]]})
        elif k == "seq":
            seq_txt = b["desc"]
            extra_par.append(f"**{b['t']}.** {b['desc']}")
        elif k == "wa":
            wa_txt = b["desc"]
            extra_par.append(f"**{b['t']}.** {b['desc']}")
        else:
            if b["items"]:
                guide.append({"t": b["t"], "items": b["items"]})
            else:
                extra_par.append(f"**{b['t']}.** {b['desc']}")
    seqd = X.get("historias", {}).get("secuencia") or seq_days(seq_txt)
    rot = X.get("historias", {}).get("rotacion") or S["rotation"]
    stickers_src = [x for x in kinds["n"]] or []
    def sticker_of(txt, k):
        m = re.match(r"^(Encuesta|Caja(?: de preguntas)?|Deslizador|Quiz|Poll|Question box|Slider)", txt or "", re.I)
        if m:
            w = m.group(1).lower()
            return {"caja": "Caja de preguntas", "poll": "Poll"}.get(w, m.group(1)[0].upper() + m.group(1)[1:].lower())
        return S["defaultSticker"][k % len(S["defaultSticker"])]
    stories = {}
    fmt_colors = {}
    pal = iter(["--t1", "--t2", "--t3", "--t4", "--t5", "--t6", "--t7", "--t8", "--t9", "--t10", "--t11"])
    def fc(f):
        if f not in fmt_colors:
            fmt_colors[f] = next(pal, "--soft")
        return f
    seq_name = ("Secuencia " if not en else "Sequence ") + palabra
    grab_name = "Día de grabación" if not en else "Recording day"
    for idx, d in enumerate(DAYS):
        dd = ds(d)
        day_items = sorted([v for v in items.values() if v["date"] == dd and v["type"] not in ("grabacion", "reserva") and not v.get("optional")], key=lambda v: v.get("slot", 0))
        pick = lambda lst, off=0: lst[(idx + off) % len(lst)] if lst else ""
        fmt = rot[d.weekday()][1]
        goal = S["goals"].get(fmt, "")
        mtext = pick(kinds["m"]) or "—"
        mdtext = pick(kinds["md"])
        if day_items:
            mdtext = (mdtext + "\n" if mdtext else "") + S["recomparte"].format(t=day_items[0]["title"])
        ttext = "\n".join(filter(None, [pick(kinds["t"]), pick(kinds["n"])]))
        sticker = sticker_of(pick(kinds["n"]), idx)
        if d in gdays:
            fmt, goal = grab_name, S["goals"].get("Día de grabación" if not en else "Recording day", "")
            mtext = S["grabM"] + "\n" + mtext
        if (dia(d) if plan else d.day) in seqd and dd not in ("2026-12-24", "2026-12-25", "2026-12-31"):
            fmt, goal = seq_name, S["goals"].get("Secuencia" if not en else "Sequence", "")
            ttext = S["seqText"].format(PALABRA=palabra) + "\n" + pick(kinds["n"])
        if dd in hol:
            short = hol[dd][0]
            if dd in ("2026-12-24", "2026-12-25", "2026-12-31", "2026-12-08", "2026-12-12"):
                fmt, goal = short, hol[dd][1]
                ttext = S["holText"] + ("\n" + pick(kinds["n"]) if dd in ("2026-12-08", "2026-12-12") else "")
                if dd in ("2026-12-24", "2026-12-25", "2026-12-31"):
                    sticker = "—"
            else:
                goal = (goal + " " + hol[dd][1]).strip()
        fc(fmt)
        stories[dd] = {"format": fmt, "goal": goal, "mText": mtext.strip(), "mdText": mdtext.strip(), "tText": ttext.strip(), "sticker": sticker, "m": False, "md": False, "t": False}
    for _, f in rot:
        fc(f)
    fmt_colors[grab_name] = "--t-grab"
    fmt_colors[seq_name] = "--gold"

    # Semanas
    wk_heads = {int(m.group(1)): m.group(2) for m in re.finditer(r"^#{1,2}\s+(?:Semana|Week)\s+(\d)\s*·\s*[^·\n]*(?:·\s*(.+))?$", md, re.M) if m.group(2)}
    WEEKS = []
    for i, s in enumerate(WEEK_STARTS):
        e = min(s + timedelta(6), LAST)
        wd = [d for d in DAYS if week_index(d) == i]
        feedw = [v for v in items.values() if v["date"] in map(ds, wd) and v["type"] not in ("grabacion",) and not v.get("optional")]
        cnt = {}
        for v in feedw:
            cnt[TYPES[v["type"]]["name"]] = cnt.get(TYPES[v["type"]]["name"], 0) + 1
        mix = ", ".join(f"{n} {k.lower()}" for k, n in sorted(cnt.items(), key=lambda x: -x[1]))
        gd = [str(d.day) for d in gdays if d in wd]
        sq = [str(x) for x in seqd if any(d.day == x for d in wd)]
        if plan:
            gd = [f"día {dia(d)}" for d in gdays if d in wd]
            sq = [f"día {x}" for x in seqd if any(dia(d) == x for d in wd)]
        hl = [f"{date.fromisoformat(k).day} {v[0]}" for k, v in hol.items() if date.fromisoformat(k) in wd and v[0] not in ("Posadas",)]
        if any(v[0] == "Posadas" for k, v in hol.items() if date.fromisoformat(k) in wd):
            hl.append("Posadas")
        Lg = ("Grabación", "Secuencia", "Días señalados") if not en else ("Recording", "Sequence", "Holidays")
        note = " · ".join(filter(None, [mix, (f"{Lg[0]}: " + ", ".join(gd)) if gd else "", (f"{Lg[1]} {palabra}: " + ", ".join(sq)) if sq else "", (f"{Lg[2]}: " + ", ".join(hl)) if hl else ""]))
        focus = (wk_heads.get(i + 1 if plan else i + 2) or "").strip('"“” ')
        s0 = max(s, FIRST) if X.get("desde") else s  # flag: la primera semana se nombra desde el día de arranque
        WEEKS.append({"start": ds(s), "name": (f"Semana {i + 1} · Días {dia(s)}–{dia(e)}" if plan else f"Semana {i + 2} · {s0.day}–{e.day} dic" if not en else f"Week {i + 2} · Dec {s0.day}–{e.day}"), "focus": focus, "note": note, "lead": i == 0})

    # Niveles: el máximo realista del mes reparte 8 escalones
    feed_xp = sum(TYPES[v["type"]]["xp"] for v in items.values() if not v.get("optional"))
    max_xp = feed_xp + len(DAYS) * (3 * 5 + 10) + len(DAYS) * (3 * 10 + 5 * 5 + 20)
    names = ["Calentando", "Algo es algo", "No está mal", "Vamos bien", "Wow, estás haciendo algo", "Esto ya es otra cosa", "Máquina de contenido", "Eres un pro"]
    if en:
        names = ["Warming up", "Something's something", "Not bad", "Getting there", "Wow, you're doing it", "This is another level", "Content machine", "Total pro"]
    fr = [0, .04, .10, .18, .28, .40, .55, .72]
    LEVELS = [[int(round(max_xp * f / 10.0)) * 10, n] for f, n in zip(fr, names)]

    # Conversaciones y Mi día
    conv = copy.deepcopy(G.CONV_EN if en else G.CONV_ES)
    midia = copy.deepcopy(G.MIDIA_EN if en else G.MIDIA_ES)
    for sid, vs in X.get("variantesExtra", {}).items():
        s = next((s for s in conv["situaciones"] if s["id"] == sid), None)
        if s:
            if X.get("variantesSolo"):  # solo las del nicho, sin las genéricas
                s["variantes"] = vs
            else:
                s["variantes"] = vs + s["variantes"] if X.get("variantesPrimero", True) else s["variantes"] + vs
    for sid, ov in X.get("situacionesOverride", {}).items():  # cambia 'cuando', 'sigue', 'nota'… de una situación
        s = next((s for s in conv["situaciones"] if s["id"] == sid), None)
        if s:
            s.update(ov)
    if plan:  # fuera las variantes ligadas a diciembre
        for s in conv["situaciones"]:
            s["variantes"] = [v for v in s["variantes"] if not re.search(r"diciembre|navidad", v.get("label", ""), re.I)]
    deep_merge(conv, X.get("conv", {}))
    deep_merge(midia, X.get("midia", {}))
    voz = {"tema": "nutrición y entrenamiento" if not en else "nutrition and training", "quien": "[a quién ayudas]", "ayudo": "[lo que consigues]",
           "meta": "100 al día en 2 rondas de 50" if not en else "100 a day in 2 rounds of 50"}
    voz.update(X.get("voz", {}))
    voz["palabra"], voz["PALABRA"] = palabra.lower(), palabra
    def fill(o, is_msg=False):
        if isinstance(o, str):
            s = o
            for k, v in voz.items():
                s = s.replace("{" + k + "}", v)
            if mx:
                for a, b in [(r"\bmóvil\b", "celular"), (r"\bordenador\b", "computadora"), (r"\bvídeos\b", "videos"), (r"\bvídeo\b", "video"), (r"\bApunta\b", "Anota"), (r"\bapunta\b", "anota")]:
                    s = re.sub(a, b, s)
                if is_msg:
                    for a, b in [(r"\bvale\b", "va"), (r"\bhicisteis\b", "hicieron"), (r"\bapuntado\b", "anotado"), (r"te viene mejor", "te queda mejor"), (r"te va bien", "te queda bien")]:
                        s = re.sub(a, b, s)
            return s
        if isinstance(o, list):
            return [fill(x, is_msg) for x in o]
        if isinstance(o, dict):
            return {k: fill(v, is_msg or k in ("msgs", "sigue", "txt")) for k, v in o.items()}
        return o
    conv = fill(conv)
    midia = fill(midia)
    if plan and X.get("reemplazos"):  # flag: cambios de texto en Conversaciones y Mi día
        def repl(o):
            if isinstance(o, str):
                for a, b in X["reemplazos"]:
                    o = o.replace(a, b)
                return o
            if isinstance(o, list):
                return [repl(x) for x in o]
            if isinstance(o, dict):
                return {k: repl(v) for k, v in o.items()}
            return o
        conv, midia = repl(conv), repl(midia)
    conv["crmUrl"] = crm_url
    errs = []
    for s in conv["situaciones"]:
        for v in s["variantes"]:
            errs += check_style([m if isinstance(m, str) else m["txt"] for m in v["msgs"]], s["t"] + " / " + v.get("label", ""))
        if s.get("sigue"):
            errs += check_style(s["sigue"], s["t"] + " / sigue")
    errs += check_style([m["txt"] for m in conv["recorrido"] if m.get("who") == "me"], "recorrido")
    # 'oye' una vez como mucho en todo el hilo de cada situación
    for s in conv["situaciones"]:
        allm = " ".join(m if isinstance(m, str) else m["txt"] for v in s["variantes"] for m in v["msgs"])
        if len(re.findall(r"\boye\b", allm)) > 1:
            errs.append(f"{s['t']}: 'oye' repetido")
    if E:  # en inglés, "hey" como mucho una vez por hilo
        for s in conv["situaciones"]:
            allm = " ".join(m if isinstance(m, str) else m["txt"] for v in s["variantes"] for m in v["msgs"])
            for v in s["variantes"]:
                vm_ = " ".join(m if isinstance(m, str) else m["txt"] for m in v["msgs"])
                if len(re.findall(r"\bhey\b", vm_)) > 1:
                    errs.append(f"{s['t']} / {v.get('label', '')}: 'hey' repetido")
    if errs:
        print("ESTILO DE CONVERSACIONES:\n  " + "\n  ".join(errs))
        sys.exit(1)
    if not midia.get("semana"):
        dn = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"] if not en else ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        sem = []
        for k in range(7):
            if E:
                parts = (["**Batch recording** (3 blocks in a row)"] if k in grab_cfg["dias"] else []) + ["Conversations ×2 (morning and evening)" if k != 6 else "Conversations: 1 round + replies"]
                if k not in grab_cfg["dias"] and k < 5:
                    parts.append("editing with Claude" if k % 2 else "academy")
                if k == 5:
                    parts.append("week review: Volume log")
                if (ytp or yt_cfg["semanal"]) and k == yday:
                    parts.append("**YouTube** of the week")
                if k == 6:
                    parts.append("plan the week: scripts and shot list")
                parts.append("CRM at the end of the day")
                sem.append([dn[k], " · ".join(parts)])
                continue
            parts = []
            if k in grab_cfg["dias"]:
                parts.append("**Grabación por lotes** (3 bloques seguidos)")
            parts.append("Conversaciones ×2 (mañana y tarde-noche)" if k != 6 else "Conversaciones: 1 tanda + responder")
            if k not in grab_cfg["dias"] and k < 5:
                parts.append("edición con Claude" if k % 2 else "academia")
            if k == 5:
                parts.append("revisión de la semana: Registro de volumen")
            if (ytp or yt_cfg["semanal"]) and k == yday:
                parts.append("**YouTube** de la semana")
            if k == 6:
                parts.append("preparar la semana: guiones y lista de planos")
            parts.append("CRM al cerrar")
            sem.append([dn[k], " · ".join(parts)])
        midia["semana"] = sem

    # Rotación y guía de historias para la cabecera
    S_cfg = {"label": S["label"], "h": S["h"], "rules": S["rules"], "rotation": rot, "guide": guide,
             "extra": [p for p in ([" ".join(st["intro"])] if st["intro"] else []) + extra_par]}
    if seqd and plan:
        S_cfg["rules"] = S_cfg["rules"][:-1] + [["Secuencia " + palabra + ":", "días " + ", ".join(str(x) for x in seqd[:-1]) + (" y " if len(seqd) > 1 else "") + str(seqd[-1]) + "."]]
    elif seqd:
        S_cfg["rules"] = S_cfg["rules"] + [["Secuencia este mes:" if not en else "Sequence this month:", ", ".join(str(x) for x in seqd) + (" de diciembre." if not en else " December.")]]

    # Tema, cabecera y pie
    foco = re.search(r"^\*\*(?:Foco[^*]*|Focus[^*]*)\*\*\s*(.+)$", md, re.M)
    reglas = re.search(r"^\*\*(?:Reglas[^*]*|Cómo usarlo[^*]*|Rules[^*]*)\*\*\s*(.+)$", md, re.M)
    nfeed = sum(1 for v in items.values() if v["type"] not in ("grabacion", "clase") and not v.get("optional"))
    nres = sum(1 for v in items.values() if v["type"] == "reserva")
    if plan and not X.get("lede"):
        X["lede"] = (f"Tus {nfeed} piezas repartidas en {len(DAYS)} días, sin fechas: empiezas por el Día 1 cuando quieras. Toca una pieza para ver su guion y marca el check cuando esté publicada. "
                     "Historias, conversaciones y tu día en bloques, en sus pestañas. Lo que va entre [corchetes] lo completas tú.")
    lede = X.get("lede") or (f"Tus 50 piezas de diciembre repartidas del 7 al 31, {vol['porDia']} al día en el feed" + (f" (más {nres} de reserva para completar el volumen)" if nres else "")
                             + (", con YouTube cada semana" if ytp or yt_cfg["semanal"] else "") + f", una clase tipo Loom y 2 días de grabación por semana. "
                             "Toca una pieza para ver su guion y marca el check cuando esté publicada. Historias, conversaciones y tu día en bloques, en sus pestañas. Lo que va entre [corchetes] lo completas tú.")
    if en:
        lede = X.get("lede") or f"Your 50 December pieces spread from the 7th to the 31st, {vol['porDia']} a day, plus a Loom-style class and 2 batch-recording days a week. Tap a piece for its script and tick it when it's posted."
    footer = " ".join(filter(None, [foco.group(0).strip() if foco else "", reglas.group(0).strip() if reglas else "", X.get("reglas", "")]))
    reg_rules = ([f"Todo publicado y sin agobio → la semana siguiente sube a {min(vol['porDia'] + 1, vol['max'])} al día (máximo {vol['max']})",
                  f"Del 70 al 99 %, o con agobio → se mantiene en {vol['porDia']} al día", f"Menos del 70 % → baja a {vol['min']} al día y se prioriza voz en off y rol de entrenador"]
                 if not en else [f"All posted, no overwhelm → next week {min(vol['porDia'] + 1, vol['max'])} a day", f"70–99 % or overwhelmed → stay at {vol['porDia']} a day", f"Under 70 % → drop to {vol['min']} a day"])
    CFG = {
        "lang": lang, "nombre": nombre, "corto": corto, "palabra": palabra,
        "title": X.get("title", f"Plan de {len(DAYS)} días de {corto}" if plan else f"Diciembre de {corto}" if not en else f"{corto}'s December"),
        "label": X.get("label", f"{nombre} · {X.get('cuenta', '')} · plan de {len(DAYS)} días".replace(" ·  ·", " ·") if plan else f"{nombre} · {X.get('cuenta', '')} · 7–31 diciembre 2026".replace(" ·  ·", " ·") if not en else f"{nombre} · Dec 7–31, 2026"),
        "h1": X.get("h1", "Tu plan, organizado" if plan else "Tu diciembre, organizado" if not en else "Your December, organized"), "lede": lede,
        "FIRST": ds(FIRST), "LAST": ds(LAST), "storageKey": "org-" + cid + ("-" + slug(X.get("salida", "plan")) if plan else ""),
        "TYPES": TYPES, "totalsTypes": [k for k, _ in sorted(((k, sum(1 for v in items.values() if v["type"] == k)) for k in TYPES if k not in ("grabacion", "reserva", "clase", "personal")), key=lambda x: -x[1])][:4],
        "ANGLES": sorted({p["tableAngle"] for p in pieces if p["tableAngle"]}) + (["Method", "Personal brand"] if E else ["Método", "Marca personal"]),
        "LEVELS": LEVELS, "WEEKS": WEEKS, "holidays": hol_cfg, "links": links,
        "storyXP": 5, "storyBonus": 10, "dayXP": {"block": 10, "check": 5, "bonus": 20, "consulta": 25},
        "registro": {"title": "Registro de volumen" if not en else "Volume log", "h": "Cada semana medimos cuánto volumen aguantas." if not en else "Every week we measure how much volume you can sustain.",
                     "ruleTitle": "La regla para la semana siguiente" if not en else "Rule for next week", "rules": reg_rules},
        "stories": S_cfg, "storyFormats": fmt_colors, "conv": conv, "midia": midia, "footer": footer,
        "ui": G.UI_EN if en else {},
    }
    if E:
        CFG["ui"] = {**G.UI_EN, **G.UI_EN_EXTRA}
    if plan:  # sin fechas: textos de la interfaz y tarjetas de totales
        CFG["plan"] = {"dias": len(DAYS)}
        CFG["ui"] = {**CFG["ui"], **G.UI_PLAN_ES, **X.get("ui", {})}
        if X.get("totales"):
            CFG["totalsTypes"] = [k for k in X["totales"] if k in TYPES]
    if X.get("angulos"):  # flag: ángulos del desplegable
        CFG["ANGLES"] = list(X["angulos"])
    if X.get("registroReglas"):  # flag: reglas del Registro de volumen
        CFG["registro"]["rules"] = list(X["registroReglas"])
    if solo:  # solo Conversaciones y Mi día: niveles con lo que se puede sumar ahí y sin piezas ni historias en la db
        CFG["soloTabs"] = solo
        day_max = len(DAYS) * (3 * CFG["dayXP"]["block"] + len(midia.get("checks", [])) * CFG["dayXP"]["check"] + CFG["dayXP"]["bonus"])
        CFG["LEVELS"] = LEVELS = [[int(round(day_max * f / 10.0)) * 10, n] for f, n in zip(fr, names)]
        items, stories = {}, {}

    # Escribir
    tpl = open(os.path.join(HERE, "plantilla.html"), encoding="utf-8").read()
    cfg_js = "const CFG = " + json.dumps(CFG, ensure_ascii=False, indent=1).replace("</", "<\\/") + ";\n"
    out = re.sub(r"/\*CFG-START\*/.*?/\*CFG-END\*/", lambda m: "/*CFG-START*/\n" + cfg_js + "/*CFG-END*/", tpl, flags=re.S)
    tcss = theme_css(X.get("theme"))
    if tcss:
        out = re.sub(r"/\*THEME-START\*/.*?/\*THEME-END\*/", lambda m: "/*THEME-START*/\n" + tcss + "\n/*THEME-END*/", out, flags=re.S)
    out = re.sub(r"^<title>.*?</title>", f"<title>{H.escape(CFG['title'])}</title>", out)
    if solo:
        out = solo_patch(out)
    if plan:
        out = plan_patch(out)
    dest = os.path.join(folder, X["salida"]) if X.get("salida") else os.path.join(folder, "calendario")
    os.makedirs(dest, exist_ok=True)
    open(os.path.join(dest, "index.html"), "w", encoding="utf-8").write(out)
    for f in glob.glob(os.path.join(dest, "writes-*.json")):
        os.remove(f)
    writes = [{"op": "set", "collection": "items", "doc_id": k, "data": v} for k, v in sorted(items.items(), key=lambda kv: (kv[1]["date"], kv[1].get("slot", 0)))]
    writes += [{"op": "set", "collection": "stories", "doc_id": k, "data": v} for k, v in stories.items()]
    n = 0
    for i in range(0, len(writes), 50):
        n += 1
        json.dump(writes[i:i + 50], open(os.path.join(dest, f"writes-{n}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # Resumen
    cnt = {}
    for v in items.values():
        cnt[v["type"]] = cnt.get(v["type"], 0) + 1
    print(f"{nombre}: {len(pieces)} piezas leídas · palabra {palabra} · país {pais} · {lang} · {vol['porDia']}/día · YouTube {'sí' if ytp or yt_cfg['semanal'] else 'no'}")
    print(f"  items {len(items)} ({', '.join(f'{k} {n}' for k, n in sorted(cnt.items()))}) · stories {len(stories)} · writes {len(writes)} en {n} archivos")
    print(f"  grabación: {', '.join(str(d.day) for d in gdays)} · secuencia: {seqd} · niveles hasta {LEVELS[-1][0]} XP")
    for w in warns:
        print("  AVISO:", w)
    return items, stories


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
