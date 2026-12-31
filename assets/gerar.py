"""Gera os SVGs do README do perfil (tema claro e escuro).

Uso:  python assets/gerar.py
Edite os textos em PROJETOS / OUTROS / STACK e rode de novo.
Só SVG puro: sem fontes externas, sem foreignObject, animações em SMIL/CSS.
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

TEMAS = {
    "dark": dict(bg="#0d1117", surf="#161b22", surf2="#1c2330", borda="#30363d", txt="#e6edf3",
                 mut="#8b949e", fraco="#6e7681", amber="#F2C811", teal="#2DD4BF", coral="#FF7B72",
                 blue="#58A6FF", green="#3FB950", kw="#FF7B72", strc="#A5D6FF", fn="#D2A8FF"),
    "light": dict(bg="#ffffff", surf="#f6f8fa", surf2="#eef1f4", borda="#d0d7de", txt="#1f2328",
                  mut="#59636e", fraco="#818b98", amber="#9a6700", teal="#0f766e", coral="#cf222e",
                  blue="#0969da", green="#1a7f37", kw="#cf222e", strc="#0a3069", fn="#8250df"),
}


def e(s):
    return escape(s, quote=True)


def svg(w, h, corpo, titulo):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{e(titulo)}"><title>{e(titulo)}</title>{corpo}</svg>\n')


def salvar(nome, tema, conteudo):
    (OUT / f"{nome}-{tema}.svg").write_text(conteudo, encoding="utf-8")


# ---------------------------------------------------------------- cabeçalho
CONSULTA = [
    [("SELECT", "kw"), (" nome, cargo, foco, cidade", "txt")],
    [("FROM", "kw"), ("   pessoas", "txt")],
    [("WHERE", "kw"), ("  usuario = ", "txt"), ("'GabrielMendesdc'", "strc"), (";", "txt")],
]
RESULTADO = [("nome", "Gabriel Mendes de Campos", 0),
             ("cargo", "Analista de Dados", 250),
             ("foco", "Python · SQL · Power BI", 420),
             ("cidade", "Mogi Guaçu – SP", 630)]


def cabecalho(t):
    c = TEMAS[t]
    W, H = 900, 330
    cw, fs = 9.6, 16          # largura fixa por caractere (textLength) e tamanho da fonte
    x0, y0, lh = 64, 92, 26
    vel = 0.045               # segundos por caractere
    p = [f'<style>.m{{font-family:{MONO};font-size:{fs}px}}.s{{font-family:{SANS}}}'
         '@keyframes pisca{0%,49%{opacity:1}50%,100%{opacity:0}}.cur{animation:pisca 1s step-end infinite}'
         '@keyframes ping{0%{r:5;opacity:.7}100%{r:14;opacity:0}}.ping{animation:ping 1.6s ease-out infinite}'
         '@media (prefers-reduced-motion:reduce){.cur,.ping{animation:none}}</style>',
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{c["surf"]}" stroke="{c["borda"]}"/>',
         f'<path d="M1 15a14 14 0 0 1 14-14h{W-30}a14 14 0 0 1 14 14v29H1z" fill="{c["surf2"]}"/>',
         f'<line x1="1" y1="44" x2="{W-1}" y2="44" stroke="{c["borda"]}"/>']
    for i, cor in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        p.append(f'<circle cx="{24+i*20}" cy="22.5" r="6" fill="{cor}"/>')
    p.append(f'<rect x="96" y="8" width="128" height="37" rx="6" fill="{c["surf"]}" stroke="{c["borda"]}"/>'
             f'<rect x="97" y="38" width="126" height="8" fill="{c["surf"]}"/>'
             f'<text x="114" y="31" class="m" font-size="13" fill="{c["txt"]}" style="font-size:13px">perfil.sql</text>'
             f'<text x="{W-24}" y="28" class="m" text-anchor="end" fill="{c["fraco"]}" style="font-size:12px">'
             f'PostgreSQL · conectado</text>'
             f'<circle cx="{W-196}" cy="24" r="4" fill="{c["green"]}"/>')

    t_ini = 0.4
    css = []
    for n, linha in enumerate(CONSULTA):
        y = y0 + n * lh
        p.append(f'<text x="{x0-22}" y="{y}" class="m" text-anchor="end" fill="{c["fraco"]}">{n+1}</text>')
        total = sum(len(s) for s, _ in linha)
        dur = total * vel
        largura = total * cw + 4
        x = x0
        for s, cor in linha:
            p.append(f'<text x="{x:.1f}" y="{y}" class="m" fill="{c[cor]}" textLength="{len(s)*cw:.1f}" '
                     f'lengthAdjust="spacingAndGlyphs" xml:space="preserve">{e(s)}</text>')
            x += len(s) * cw
        # cortina da cor do fundo que desliza para a direita, revelando letra por letra
        p.append(f'<rect class="cort l{n}" x="{x0}" y="{y-fs}" width="{largura:.1f}" height="{fs+8}" fill="{c["surf"]}"/>')
        p.append(f'<rect class="cur l{n}" x="{x0}" y="{y-fs+2}" width="2" height="{fs+2}" fill="{c["blue"]}"/>')
        ultimo = n == len(CONSULTA) - 1
        # cortina e cursor compartilham uma linha do tempo que começa em 0 s:
        # parados (e o cursor invisível) até a vez da linha, depois andam em passos de 1 caractere.
        fim = t_ini + dur
        ini = t_ini / fim * 100
        dx = total * cw + 1
        css.append(f'.cort.l{n}{{animation:rev{n} {fim:.2f}s linear both}}'
                   f'@keyframes rev{n}{{0%{{transform:translateX(0);animation-timing-function:step-end}}'
                   f'{ini:.2f}%{{transform:translateX(0);animation-timing-function:steps({total},end)}}'
                   f'100%{{transform:translateX({dx:.1f}px)}}}}')
        if ultimo:
            css.append(f'.cur.l{n}{{animation:mv{n} {fim:.2f}s linear both,pisca 1s step-end {fim:.2f}s infinite}}')
        else:
            css.append(f'.cur.l{n}{{animation:mv{n} {fim:.2f}s linear both,some .01s {fim:.2f}s forwards}}')
        css.append(f'@keyframes mv{n}{{0%{{opacity:0;transform:translateX(0);animation-timing-function:step-end}}'
                   f'{ini:.2f}%{{opacity:1;transform:translateX(0);animation-timing-function:steps({total},end)}}'
                   f'100%{{opacity:1;transform:translateX({dx:.1f}px)}}}}')
        t_ini = t_ini + dur + 0.25

    tr = t_ini + 0.2
    ts = tr + 0.7
    css.append(f'.res{{animation:entra .5s ease-out {tr:.2f}s both}}.sts{{animation:entra .5s ease-out {ts:.2f}s both}}'
               '@keyframes entra{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}'
               '@keyframes some{from{opacity:1}to{opacity:0}}'
               '@media (prefers-reduced-motion:reduce){.cort,.cur,.res,.sts{animation:none!important}.cort,.cur{display:none}}')
    p.insert(1, "<style>" + "".join(css) + "</style>")

    # resultado
    ry = 186
    g = [f'<g class="res">',
         f'<line x1="24" y1="{ry-24}" x2="{W-24}" y2="{ry-24}" stroke="{c["borda"]}" stroke-dasharray="3 5"/>',
         f'<text x="24" y="{ry-4}" class="m" fill="{c["mut"]}" style="font-size:12px">'
         f'<tspan fill="{c["green"]}">✓</tspan>  1 linha retornada · 0,004 s</text>',
         f'<rect x="24" y="{ry+8}" width="{W-48}" height="76" rx="8" fill="{c["bg"]}" stroke="{c["borda"]}"/>',
         f'<line x1="24" y1="{ry+40}" x2="{W-24}" y2="{ry+40}" stroke="{c["borda"]}"/>']
    for col, val, dx in RESULTADO:
        x = 44 + dx
        if dx:
            g.append(f'<line x1="{x-20}" y1="{ry+8}" x2="{x-20}" y2="{ry+84}" stroke="{c["borda"]}"/>')
        g.append(f'<text x="{x}" y="{ry+29}" class="m" fill="{c["mut"]}" style="font-size:12px">{e(col)}</text>')
        peso = "700" if col == "nome" else "500"
        g.append(f'<text x="{x}" y="{ry+68}" class="s" fill="{c["txt"]}" font-size="16" font-weight="{peso}">{e(val)}</text>')
    g.append('</g>')
    p += g

    # status
    p.append(f'<g class="sts">'
             f'<circle class="ping" cx="38" cy="{H-24}" r="5" fill="{c["green"]}"/>'
             f'<circle cx="38" cy="{H-24}" r="5" fill="{c["green"]}"/>'
             f'<text x="54" y="{H-19}" class="s" font-size="14" fill="{c["txt"]}">Disponível para vagas de '
             f'<tspan font-weight="700">Dados / BI</tspan>'
             f'<tspan fill="{c["mut"]}"> · Campinas e região ou remoto</tspan></text></g>')
    salvar("header", t, svg(W, H, "".join(p), "Gabriel Mendes de Campos — Analista de Dados · Python, SQL, Power BI · Mogi Guaçu, SP"))


# ---------------------------------------------------------------- faixa de stack
STACK = [("Python", "blue"), ("Pandas", "blue"), ("SQL", "teal"), ("MySQL", "teal"), ("Power BI", "amber"),
         ("DAX", "amber"), ("Power Query", "amber"), ("Excel", "green"), ("Jupyter", "coral"), ("Git", "coral")]


def stack(t):
    c = TEMAS[t]
    larg = [int(len(n) * 8.2) + 34 for n, _ in STACK]
    gap = 8
    W = sum(larg) + gap * (len(STACK) - 1) + 2
    H = 38
    p = []
    x = 1
    for (nome, cor), w in zip(STACK, larg):
        p.append(f'<rect x="{x}" y="1" width="{w}" height="{H-2}" rx="{(H-2)/2}" fill="{c["surf"]}" stroke="{c["borda"]}"/>'
                 f'<circle cx="{x+16}" cy="{H/2}" r="4" fill="{c[cor]}"/>'
                 f'<text x="{x+26}" y="{H/2+5}" font-family="{SANS}" font-size="14" font-weight="600" fill="{c["txt"]}">{e(nome)}</text>')
        x += w + gap
    salvar("stack", t, svg(W, H, "".join(p), "Ferramentas: " + ", ".join(n for n, _ in STACK)))


# ---------------------------------------------------------------- títulos de seção
SECOES = {"sec-projetos": ("01", "projetos em destaque"),
          "sec-outros": ("02", "outros projetos"),
          "sec-stack": ("00", "ferramentas")}


def secao(nome, num, texto, t):
    c = TEMAS[t]
    W, H = 900, 36
    tw = len(texto) * 9.6 + 60
    corpo = (f'<text x="0" y="24" font-family="{MONO}" font-size="14" fill="{c["blue"]}">{num}</text>'
             f'<text x="30" y="24" font-family="{MONO}" font-size="16" font-weight="700" fill="{c["txt"]}">{e(texto)}</text>'
             f'<line x1="{tw}" y1="19" x2="{W}" y2="19" stroke="{c["borda"]}"/>')
    salvar(nome, t, svg(W, H, corpo, texto))


# ---------------------------------------------------------------- glyphs dos cartões
def glyph(tipo, c, cor, x, y):
    """Mini gráfico 72x48 no canto do cartão, animado ao carregar."""
    a = c[cor]
    if tipo == "barras":   # custo unitário decomposto
        hs = [18, 30, 24, 40, 34]
        s = ""
        for i, h in enumerate(hs):
            bx = x + i * 15
            s += (f'<rect x="{bx}" y="{y+48-h}" width="10" height="{h}" rx="2" fill="{a}" opacity="{0.45+i*0.12:.2f}" '
                  f'style="transform-box:fill-box;transform-origin:bottom;animation:cresce .6s ease-out {0.2+i*0.08:.2f}s both"/>')
        return '<style>@keyframes cresce{from{transform:scaleY(0)}}</style>' + s
    if tipo == "download":  # nota descendo para a pasta
        return (f'<rect x="{x+18}" y="{y}" width="34" height="42" rx="4" fill="none" stroke="{a}" stroke-width="2"/>'
                f'<line x1="{x+25}" y1="{y+12}" x2="{x+45}" y2="{y+12}" stroke="{a}" stroke-width="2" opacity=".6"/>'
                f'<line x1="{x+25}" y1="{y+20}" x2="{x+45}" y2="{y+20}" stroke="{a}" stroke-width="2" opacity=".6"/>'
                f'<line x1="{x+25}" y1="{y+28}" x2="{x+38}" y2="{y+28}" stroke="{a}" stroke-width="2" opacity=".6"/>'
                f'<style>@keyframes desce{{0%,100%{{transform:translateY(-3px)}}50%{{transform:translateY(2px)}}}}</style>'
                f'<g style="animation:desce 1.8s ease-in-out infinite"><path d="M{x+60} {y+26}v16m-6-6 6 6 6-6" stroke="{a}" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                f'</g>')
    if tipo == "estrela":   # star schema
        cx, cy = x + 36, y + 24
        s = ""
        for dx, dy in ((-28, -16), (28, -16), (-28, 16), (28, 16)):
            s += (f'<line x1="{cx}" y1="{cy}" x2="{cx+dx}" y2="{cy+dy}" stroke="{a}" stroke-width="1.6" opacity=".55"/>'
                  f'<rect x="{cx+dx-7}" y="{cy+dy-6}" width="14" height="12" rx="2" fill="{c["surf"]}" stroke="{a}" stroke-width="1.6"/>')
        return s + f'<rect x="{cx-10}" y="{cy-9}" width="20" height="18" rx="3" fill="{a}"/>'
    if tipo == "linha":     # evolução por partida
        pts = [(0, 38), (12, 30), (24, 34), (36, 20), (48, 24), (60, 10), (72, 6)]
        d = "M" + " L".join(f"{x+px} {y+py}" for px, py in pts)
        return (f'<path d="{d}" fill="none" stroke="{a}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" '
                f'stroke-dasharray="120" style="animation:traca 1.2s ease-out .2s both"/>'
                f'<circle cx="{x+72}" cy="{y+6}" r="3.5" fill="{a}" style="animation:aparece .3s 1.3s both"/>'
                '<style>@keyframes traca{from{stroke-dashoffset:120}to{stroke-dashoffset:0}}@keyframes aparece{from{opacity:0}}</style>')
    if tipo == "tabelas":   # modelo relacional
        s = ""
        for bx, by in ((0, 4), (44, 0), (44, 30)):
            s += (f'<rect x="{x+bx}" y="{y+by}" width="28" height="18" rx="3" fill="{c["surf"]}" stroke="{a}" stroke-width="1.6"/>'
                  f'<line x1="{x+bx}" y1="{y+by+7}" x2="{x+bx+28}" y2="{y+by+7}" stroke="{a}" stroke-width="1.6"/>')
        return s + (f'<path d="M{x+28} {y+13}h8v-4h8M{x+36} {y+13}v26h8" fill="none" stroke="{a}" stroke-width="1.6" opacity=".7"/>')
    if tipo == "rosca":     # donut do dashboard
        cx, cy, r = x + 48, y + 24, 18
        circ = 2 * 3.14159 * r
        s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c["borda"]}" stroke-width="8"/>'
        off = 0
        for frac, op in ((0.5, 1), (0.3, 0.65), (0.2, 0.35)):
            seg = circ * frac
            s += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{a}" stroke-opacity="{op}" stroke-width="8" '
                  f'stroke-dasharray="{seg-2:.1f} {circ:.1f}" stroke-dashoffset="{-off:.1f}" transform="rotate(-90 {cx} {cy})" '
                  f'style="animation:gira .9s ease-out .3s both"/>')
            off += seg
        return '<style>@keyframes gira{from{stroke-dasharray:0 200}}</style>' + s
    if tipo == "rede":      # roteador de modelos
        return (f'<circle cx="{x+10}" cy="{y+24}" r="6" fill="{a}"/>'
                + "".join(f'<path d="M{x+16} {y+24}C{x+34} {y+24} {x+34} {y+ty} {x+52} {y+ty}" fill="none" stroke="{a}" stroke-width="1.6" opacity=".6"/>'
                          f'<circle cx="{x+58}" cy="{y+ty}" r="5" fill="none" stroke="{a}" stroke-width="1.8"/>' for ty in (6, 24, 42)))
    if tipo == "escudo":
        return (f'<path d="M{x+36} {y}l20 7v14c0 13-9 22-20 27c-11-5-20-14-20-27V{y+7}z" fill="none" stroke="{a}" stroke-width="2"/>'
                f'<path d="M{x+28} {y+24}l6 6 11-12" fill="none" stroke="{a}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
    if tipo == "mira":
        return (f'<circle cx="{x+36}" cy="{y+24}" r="16" fill="none" stroke="{a}" stroke-width="2"/>'
                f'<path d="M{x+36} {y+2}v10M{x+36} {y+36}v10M{x+14} {y+24}h10M{x+48} {y+24}h10" stroke="{a}" stroke-width="2" stroke-linecap="round"/>'
                f'<circle cx="{x+36}" cy="{y+24}" r="2.5" fill="{a}"/>')
    if tipo == "radar":     # varredura do AutoNews
        cx, cy = x + 48, y + 24
        s = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{a}" stroke-width="1.4" opacity="{op}"/>'
                    for r, op in ((22, .9), (14, .45), (6, .3)))
        s += f'<path d="M{cx-22} {cy}h44M{cx} {cy-22}v44" stroke="{a}" stroke-width="1" opacity=".3"/>'
        s += (f'<g style="transform-origin:{cx}px {cy}px;animation:varre 3s linear infinite">'
              f'<path d="M{cx} {cy}L{cx} {cy-22}A22 22 0 0 0 {cx-15.6} {cy-15.6}z" fill="{a}" opacity=".3"/>'
              f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy-22}" stroke="{a}" stroke-width="2" stroke-linecap="round"/></g>')
        for bx, by, d in ((10, -9, 0.4), (-12, 8, 1.6), (6, 13, 1.1)):
            s += f'<circle cx="{cx+bx}" cy="{cy+by}" r="2.6" fill="{a}" style="animation:pisca 3s {d}s infinite"/>'
        return ('<style>@keyframes varre{to{transform:rotate(360deg)}}@keyframes pisca{0%,100%{opacity:.25}8%{opacity:1}}'
                '@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>' + s)
    return ""


# ---------------------------------------------------------------- cartões
PROJETOS = [
    ("card-nfe", "ETL · FISCAL", "Leitor de NF-e e custo unitário",
     ["Lê XMLs de notas de 7 lojas e calcula o custo real", "por unidade: ICMS-ST, FCP, IPI, descontos e caixa."],
     "Python · Pandas · XML", "amber", "barras"),
    ("card-spy", "INTEGRAÇÃO · SEFAZ", "Gb-Spy-NFE",
     ["Baixa da SEFAZ as NF-e emitidas contra um CNPJ,", "com certificado A1, e entrega um CSV para o Excel."],
     "Python · DF-e · XML", "teal", "download"),
    ("card-pbi", "BI · MODELAGEM", "Dashboards em Power BI",
     ["Modelagem star schema, medidas DAX e", "relatórios financeiros."],
     "Power BI · DAX · Power Query", "amber", "estrela"),
    ("card-cs2", "ANÁLISE · ESPORTS", "Análise de demos de CS2",
     ["Métricas por jogador, comparação com o lobby,", "histórico, gráficos e metas de treino."],
     "Python · Pandas · Matplotlib", "blue", "linha"),
    ("card-autonews", "PIPELINE · IA", "AutoNews",
     ["Coleta notícias, resume e traduz com IA local", "e publica dois sites que se atualizam sozinhos."],
     "Python · NewsAPI · Ollama · Cron", "teal", "radar"),
    ("card-xbox", "DASHBOARD", "Dashboard de vendas",
     ["Painel interativo com tabelas dinâmicas", "e segmentações."],
     "Excel", "green", "rosca"),
]

OUTROS = [
    ("mini-orq", "Orquestrador", "Roteia perguntas entre IAs grátis e pagas", "blue", "rede"),
    ("mini-shield", "GbShield", "Triagem de IDOR para bug bounty autorizado", "coral", "escudo"),
    ("mini-kit", "cs2-kit-grupo", "Configs e lineups do grupo de CS2", "amber", "mira"),
]


def cartao(nome, rotulo, titulo, desc, tags, cor, tipo, t):
    c = TEMAS[t]
    W, H = 440, 196
    p = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{c["surf"]}" stroke="{c["borda"]}"/>',
         f'<path d="M1 13a12 12 0 0 1 12-12h3v{H-2}h-3a12 12 0 0 1-12-12z" fill="{c[cor]}"/>',
         f'<text x="28" y="36" font-family="{MONO}" font-size="12" font-weight="700" letter-spacing="1.2" fill="{c[cor]}">{e(rotulo)}</text>',
         glyph(tipo, c, cor, W - 100, 20),
         f'<text x="28" y="96" font-family="{SANS}" font-size="21" font-weight="700" fill="{c["txt"]}">{e(titulo)}</text>']
    for i, linha in enumerate(desc):
        p.append(f'<text x="28" y="{124+i*21}" font-family="{SANS}" font-size="14" fill="{c["mut"]}">{e(linha)}</text>')
    p.append(f'<line x1="28" y1="{H-40}" x2="{W-24}" y2="{H-40}" stroke="{c["borda"]}"/>'
             f'<text x="28" y="{H-17}" font-family="{MONO}" font-size="12" fill="{c["fraco"]}">{e(tags)}</text>'
             f'<text x="{W-24}" y="{H-17}" text-anchor="end" font-family="{SANS}" font-size="13" font-weight="600" fill="{c[cor]}">ver repo ↗</text>')
    salvar(nome, t, svg(W, H, "".join(p), f"{titulo}: {' '.join(desc)} ({tags})"))


def mini(nome, titulo, desc, cor, tipo, t):
    c = TEMAS[t]
    W, H = 290, 120
    p = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{c["surf"]}" stroke="{c["borda"]}"/>',
         f'<g transform="translate({W-86} 14) scale(.8)">{glyph(tipo, c, cor, 0, 0)}</g>',
         f'<text x="20" y="38" font-family="{SANS}" font-size="17" font-weight="700" fill="{c["txt"]}">{e(titulo)}</text>']
    palavras, linhas, atual = desc.split(), [], ""
    for w in palavras:
        if len(atual) + len(w) + 1 > 30:
            linhas.append(atual)
            atual = w
        else:
            atual = (atual + " " + w).strip()
    linhas.append(atual)
    for i, l in enumerate(linhas[:2]):
        p.append(f'<text x="20" y="{70+i*19}" font-family="{SANS}" font-size="13" fill="{c["mut"]}">{e(l)}</text>')
    p.append(f'<text x="{W-18}" y="{H-14}" text-anchor="end" font-family="{SANS}" font-size="12" font-weight="600" fill="{c[cor]}">↗</text>')
    salvar(nome, t, svg(W, H, "".join(p), f"{titulo}: {desc}"))


def botao(t):
    c = TEMAS[t]
    W, H = 150, 40
    corpo = (f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="{(H-2)/2}" fill="#0A66C2"/>'
             f'<rect x="20" y="11" width="18" height="18" rx="3" fill="#fff"/>'
             f'<text x="24" y="26" font-family="{SANS}" font-size="13" font-weight="800" fill="#0A66C2">in</text>'
             f'<text x="48" y="26" font-family="{SANS}" font-size="15" font-weight="700" fill="#fff">LinkedIn ↗</text>')
    salvar("btn-linkedin", t, svg(W, H, corpo, "LinkedIn"))


if __name__ == "__main__":
    for t in TEMAS:
        cabecalho(t)
        stack(t)
        botao(t)
        for nome, (num, texto) in SECOES.items():
            secao(nome, num, texto, t)
        for args in PROJETOS:
            cartao(*args, t)
        for args in OUTROS:
            mini(*args, t)
    print("SVGs gerados em", OUT)
