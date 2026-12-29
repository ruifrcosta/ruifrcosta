#!/usr/bin/env python3
"""Gera os SVG do README de perfil no estilo Ponto.

Uso:
  gerar.py estaticos <pasta>              cabeçalho, títulos, sobre, stack, filosofia, contacto
  gerar.py dinamicos <pasta> [dados.json] estatísticas, marcos, contribuições e projectos

Sem dados.json, os dinâmicos lêem a API GraphQL do GitHub com GITHUB_TOKEN.
Só são lidos repositórios públicos.
"""
import base64
import datetime as dt
import json
import math
import os
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONTES = HERE / 'fontes'
LOGIN = 'ruifrcosta'
W = 1200

TH = {
    'escuro': dict(card='#0A0A0A', line='#262626', soft='#161616', ink='#F2F2EE', muted='#8A8A8A',
                   dim='#3A3A3A', off='#1C1C1C', grid='#141414', red='#E5322D'),
    'claro': dict(card='#F6F6F3', line='#DCDCD7', soft='#ECECE8', ink='#111111', muted='#6B6B6B',
                  dim='#BDBDB8', off='#E2E2DD', grid='#E4E4DF', red='#E5322D'),
}
WIDTHS = json.loads((FONTES / 'larguras.json').read_text(encoding='utf-8'))
FONT_FILES = {'g': ('PontoG', 'grotesk.woff2', 'woff2'), 'm': ('PontoM', 'mono.woff2', 'woff2'),
              'd': ('PontoD', 'doto.woff', 'woff')}
FAMILY = {'g': "'PontoG','Space Grotesk','Space Grotesk Light',sans-serif",
          'm': "'PontoM','Space Mono',ui-monospace,monospace",
          'd': "'PontoD','Doto Redondo',monospace"}


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def tw(text, size, f='g', spacing=0):
    """Largura do texto em píxeis, a partir das métricas das fontes."""
    table = WIDTHS[f]
    return sum(table.get(ch, 0.6) for ch in text) * size + spacing * max(len(text) - 1, 0)


def wrap(text, size, width, f='g'):
    lines, cur = [], ''
    for word in text.split():
        test = (cur + ' ' + word).strip()
        if tw(test, size, f) > width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = test
    if cur:
        lines.append(cur)
    return lines


def svg(w, h, body, fonts='', label=''):
    css = []
    for k in fonts:
        name, file, fmt = FONT_FILES[k]
        data = base64.b64encode((FONTES / file).read_bytes()).decode()
        css.append(f"@font-face{{font-family:'{name}';src:url(data:font/{fmt};base64,{data}) format('{fmt}');}}")
    for k, fam in FAMILY.items():
        css.append(f'.{k}{{font-family:{fam}}}')
    css.append('.in{opacity:0;animation:in .7s cubic-bezier(.23,1,.32,1) forwards}'
               '@keyframes in{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}'
               '.pulse{animation:pulse 2.4s ease-in-out infinite}'
               '@keyframes pulse{0%,100%{opacity:1}50%{opacity:.25}}'
               '@media (prefers-reduced-motion: reduce){.in,.pulse,.cyc{animation:none!important;opacity:1!important}}')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(label)}"><style>{"".join(css)}</style>{body}</svg>')


def text(x, y, s, size, color, f='g', anchor='start', spacing=0, weight=None, cls='', extra=''):
    ls = f' letter-spacing="{spacing}"' if spacing else ''
    wt = f' font-weight="{weight}"' if weight else ''
    c = f' {cls}' if cls else ''
    return (f'<text x="{x:.1f}" y="{y:.1f}" class="{f}{c}" font-size="{size}" fill="{color}" '
            f'text-anchor="{anchor}"{ls}{wt}{extra}>{esc(s)}</text>')


def label(x, y, s, t, anchor='start', color=None):
    return text(x, y, s.upper(), 15, color or t['muted'], 'm', anchor, spacing=1.6)


def card(x, y, w, h, t, r=28, fill=None):
    return (f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{r}" '
            f'fill="{fill or t["card"]}" stroke="{t["line"]}"/>')


_PID = [0]


def dotgrid(x, y, w, h, pitch, color, r=1.3):
    _PID[0] += 1
    pid = f'p{_PID[0]}'
    return (f'<defs><pattern id="{pid}" x="{x}" y="{y}" width="{pitch}" height="{pitch}" patternUnits="userSpaceOnUse">'
            f'<circle cx="{pitch / 2}" cy="{pitch / 2}" r="{r}" fill="{color}"/></pattern></defs>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{pid})"/>')


# Matriz de pontos 5x7 para títulos e números grandes.
G = {
    'A': "01110 10001 10001 11111 10001 10001 10001", 'B': "11110 10001 10001 11110 10001 10001 11110",
    'C': "01110 10001 10000 10000 10000 10001 01110", 'D': "11110 10001 10001 10001 10001 10001 11110",
    'E': "11111 10000 10000 11110 10000 10000 11111", 'F': "11111 10000 10000 11110 10000 10000 10000",
    'G': "01110 10001 10000 10111 10001 10001 01111", 'H': "10001 10001 10001 11111 10001 10001 10001",
    'I': "01110 00100 00100 00100 00100 00100 01110", 'J': "00111 00010 00010 00010 00010 10010 01100",
    'K': "10001 10010 10100 11000 10100 10010 10001", 'L': "10000 10000 10000 10000 10000 10000 11111",
    'M': "10001 11011 10101 10101 10001 10001 10001", 'N': "10001 10001 11001 10101 10011 10001 10001",
    'O': "01110 10001 10001 10001 10001 10001 01110", 'P': "11110 10001 10001 11110 10000 10000 10000",
    'Q': "01110 10001 10001 10001 10101 10010 01101", 'R': "11110 10001 10001 11110 10100 10010 10001",
    'S': "01111 10000 10000 01110 00001 00001 11110", 'T': "11111 00100 00100 00100 00100 00100 00100",
    'U': "10001 10001 10001 10001 10001 10001 01110", 'V': "10001 10001 10001 10001 10001 01010 00100",
    'W': "10001 10001 10001 10101 10101 10101 01010", 'X': "10001 10001 01010 00100 01010 10001 10001",
    'Y': "10001 10001 01010 00100 00100 00100 00100", 'Z': "11111 00001 00010 00100 01000 10000 11111",
    '0': "01110 10001 10011 10101 11001 10001 01110", '1': "00100 01100 00100 00100 00100 00100 01110",
    '2': "01110 10001 00001 00010 00100 01000 11111", '3': "11110 00001 00001 01110 00001 00001 11110",
    '4': "00010 00110 01010 10010 11111 00010 00010", '5': "11111 10000 11110 00001 00001 10001 01110",
    '6': "00110 01000 10000 11110 10001 10001 01110", '7': "11111 00001 00010 00100 01000 01000 01000",
    '8': "01110 10001 10001 01110 10001 10001 01110", '9': "01110 10001 10001 01111 00001 00010 01100",
    ',': "00000 00000 00000 00000 00000 01000 10000", '.': "00000 00000 00000 00000 00000 00000 01000",
    '+': "00000 00100 00100 11111 00100 00100 00000", '-': "00000 00000 00000 11111 00000 00000 00000",
    ' ': "00000 00000 00000 00000 00000 00000 00000",
}
ADV = {'.': 4, ',': 4}
ACC = {'Í': ('I', [(2, -2)]), 'É': ('E', [(2, -2)]), 'Á': ('A', [(2, -2)]), 'Ó': ('O', [(2, -2)]),
       'Ç': ('C', [(2, 7), (1, 8)]),
       'Õ': ('O', [(1, -2), (2, -3), (3, -2), (4, -3)]), 'Ã': ('A', [(1, -2), (2, -3), (3, -2), (4, -3)])}


def matrix(s, x0, y0, pitch, r, color, off=None, cls='', delay=0):
    out, x = [], 0
    for ch in s.upper():
        base, extra = ACC.get(ch, (ch, []))
        for c, rr in extra:
            out.append((x + c, rr, True))
        rows = G.get(base, G[' ']).split()
        for rr, line in enumerate(rows):
            for c, b in enumerate(line):
                if b == '1' or off:
                    out.append((x + c, rr, b == '1'))
        x += ADV.get(base, 6)
    parts = []
    for c, rr, on in out:
        col = color if on else off
        d = f' style="animation-delay:{delay + c * 12}ms"' if cls and on else ''
        k = f' class="{cls}"' if cls and on else ''
        parts.append(f'<circle{k} cx="{x0 + c * pitch:.1f}" cy="{y0 + rr * pitch:.1f}" r="{r}" fill="{col}"{d}/>')
    return ''.join(parts), max(x - 1, 0) * pitch


def mwidth(s, pitch):
    return max(sum(ADV.get(ACC.get(c, (c, []))[0], 6) for c in s.upper()) - 1, 0) * pitch


def chip(x, y, s, t, h=44, size=19, dot=True, fill=None):
    w = tw(s, size) + (46 if dot else 32)
    out = (f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1:.1f}" height="{h - 1}" rx="{h / 2}" '
           f'fill="{fill or "none"}" stroke="{t["line"]}"/>')
    if dot:
        out += f'<circle cx="{x + 20}" cy="{y + h / 2}" r="4" fill="{t["red"]}"/>'
    out += text(x + (32 if dot else 16), y + h / 2 + size * .35, s, size, t['ink'])
    return out, w


def flow_chips(items, x, y, width, t, gap=10, h=44, size=19):
    out, cx, cy = [], x, y
    for s in items:
        w = tw(s, size) + 46
        if cx + w > x + width and cx > x:
            cx, cy = x, cy + h + gap
        c, w = chip(cx, cy, s, t, h, size)
        out.append(c)
        cx += w + gap
    return ''.join(out), cy + h - y


# ---------------------------------------------------------------- estáticos

def cabecalho(t, k):
    h = 380
    b = [card(0, 0, W, h, t, 36), dotgrid(18, 18, W - 36, h - 36, 22, t['grid'])]
    m, nw = matrix('RUI COSTA', 72, 96, 14, 5.2, t['ink'], cls='in')
    b.append(m)
    b.append(f'<circle class="pulse" cx="{72 + nw + 30}" cy="{96 + 6 * 14}" r="8" fill="{t["red"]}"/>')
    roles = ['FDAIE', 'FORWARD DEPLOYED AI ENGINEER', 'AGENTES DE IA E ORQUESTRAÇÃO', 'APPS MOBILE E WEB COM IA']
    n = len(roles)
    per = 3.2
    cyc = [f'.cyc{{opacity:0;animation:cyc {n * per}s linear infinite}}',
           f'@keyframes cyc{{0%{{opacity:0}}2%{{opacity:1}}{100 / n - 2:.2f}%{{opacity:1}}{100 / n:.2f}%{{opacity:0}}100%{{opacity:0}}}}']
    for i, r in enumerate(roles):
        mm, _ = matrix(r, 74, 240, 5.5, 2.1, t['red'] if i == 0 else t['muted'])
        b.append(f'<g class="cyc" style="animation-delay:{i * per}s">{mm}</g>')
    b.append(label(72, 330, 'FDAIE, Forward Deployed AI Engineer', t))
    b.append(label(W - 72, 330, 'Luanda, Angola', t, 'end'))
    b.append(f'<circle class="pulse" cx="{W - 186}" cy="66" r="5" fill="{t["red"]}"/>')
    b.append(label(W - 72, 71, 'Online', t, 'end', t['ink']))
    body = ''.join(b).replace('</style>', '')
    out = svg(W, h, body, 'm', 'Rui Costa. FDAIE, Forward Deployed AI Engineer. Agentes de IA e orquestração, apps mobile e web com IA. Luanda, Angola.')
    return out.replace('</style>', ''.join(cyc) + '</style>', 1)


SECCOES = [('sobre', 'SOBRE MIM'), ('stack', 'STACK'), ('estatisticas', 'ESTATÍSTICAS'),
           ('projectos', 'PROJECTOS'), ('contribuicoes', 'CONTRIBUIÇÕES'), ('filosofia', 'COMO TRABALHO'),
           ('contacto', 'CONTACTO')]


def titulo(t, idx, s):
    h = 110
    b = [f'<circle class="pulse" cx="10" cy="{h / 2}" r="7" fill="{t["red"]}"/>']
    m, mw = matrix(s, 38, h / 2 - 3 * 7, 7, 2.6, t['ink'], cls='in')
    b.append(m)
    x1 = 38 + mw + 28
    b.append(f'<line x1="{x1}" y1="{h / 2}" x2="{W - 70}" y2="{h / 2}" stroke="{t["dim"]}" stroke-dasharray="2 8" stroke-linecap="round"/>')
    b.append(label(W, h / 2 + 5, f'{idx:02d}', t, 'end'))
    return svg(W, h, ''.join(b), 'm', s.title())


SOBRE = [('Nome', 'Rui Costa'), ('Função', 'FDAIE, Forward Deployed AI Engineer'),
         ('Localização', 'Luanda, Angola'),
         ('Formação', 'Desenvolvimento de Sistemas e Engenharia de Software')]
INTERESSES = ['Agentes de IA', 'Modelos locais', 'Orquestração de agentes', 'Sistemas operativos móveis',
              'Aplicações em tempo real', 'Dados e análise']
PASSATEMPOS = ['Leitura sobre tecnologia', 'Design de interfaces', 'Projectos pessoais']


def sobre(t, k):
    pad, colw = 48, 520
    right_x = pad + colw + 40
    right_w = W - right_x - pad
    ci, ih = flow_chips(INTERESSES, right_x, 108, right_w, t)
    cp, ph = flow_chips(PASSATEMPOS, right_x, 108 + ih + 76, right_w, t)
    rows, y = [], 108
    for key, val in SOBRE:
        rows.append(label(pad, y + 4, key, t))
        lines = wrap(val, 24, colw)
        for i, ln in enumerate(lines[:2]):
            rows.append(text(pad, y + 38 + i * 30, ln, 24, t['ink']))
        y += 84 + (30 if len(lines) > 1 else 0)
    h = int(max(y + 20, 108 + ih + 76 + ph + 52))
    b = [card(0, 0, W, h, t, 32), label(pad, 68, 'Perfil', t)] + rows
    b.append(f'<line x1="{right_x - 20}" y1="48" x2="{right_x - 20}" y2="{h - 48}" stroke="{t["line"]}"/>')
    b += [label(right_x, 68, 'Interesses', t), ci, label(right_x, 108 + ih + 52, 'Passatempos', t), cp]
    alt = ('Sobre mim. ' + '. '.join(f'{a}: {v}' for a, v in SOBRE) + '. Interesses: ' + ', '.join(INTERESSES)
           + '. Passatempos: ' + ', '.join(PASSATEMPOS) + '.')
    return svg(W, h, ''.join(b), 'gm', alt)


STACK = [
    ('Linguagens e frameworks', ['TypeScript', 'JavaScript', 'Python', 'Kotlin', 'React', 'Next.js', 'React Native',
                                 'Expo', 'Node.js', 'Tailwind CSS']),
    ('IA e agentes', ['llama.cpp', 'Modelos locais GGUF', 'MCP', 'Agentes e skills', 'Orquestração multi-agente',
                      'RAG']),
    ('Dados e backend', ['Supabase', 'Neon', 'PostgreSQL', 'MongoDB', 'Edge Functions', 'Realtime']),
    ('DevOps e ferramentas', ['Docker', 'Git', 'GitHub Actions', 'Vercel', 'Cloudflare', 'EAS', 'Figma']),
]


def stack(t, k):
    gap, pad = 20, 36
    cw = (W - gap) / 2
    cells, heights = [], []
    for i, (title, items) in enumerate(STACK):
        c, ch = flow_chips(items, 0, 0, cw - 2 * pad, t, gap=10, h=42, size=18)
        heights.append(ch)
        cells.append((title, items, c))
    rh = [max(heights[0], heights[1]) + 140, max(heights[2], heights[3]) + 140]
    b = []
    for i, (title, items, c) in enumerate(cells):
        col, row = i % 2, i // 2
        x = col * (cw + gap)
        y = 0 if row == 0 else rh[0] + gap
        b.append(card(x, y, cw, rh[row], t, 28))
        b.append(label(x + pad, y + 54, title, t))
        b.append(label(x + cw - pad, y + 54, f'{len(items):02d}', t, 'end', t['ink']))
        b.append(f'<g transform="translate({x + pad},{y + 86})">{c}</g>')
    h = rh[0] + gap + rh[1]
    alt = 'Stack. ' + ' '.join(f'{a}: {", ".join(v)}.' for a, v in STACK)
    return svg(W, h, ''.join(b), 'gm', alt)


FILOSOFIA = [('Perto do problema', 'Trabalho junto de quem usa o sistema e levo a IA até ao ambiente real do negócio.'),
             ('IA em produção', 'Entrego sistemas que correm, com testes, registos e decisões humanas nos pontos críticos.'),
             ('Dados sob controlo', 'Uso modelos locais e dados no dispositivo sempre que a privacidade o exige.')]


def filosofia(t, k):
    gap, pad = 20, 34
    cw = (W - 2 * gap) / 3
    h = 330
    b = []
    for i, (title, body) in enumerate(FILOSOFIA):
        x = i * (cw + gap)
        b.append(card(x, 0, cw, h, t, 28))
        m, _ = matrix(f'0{i + 1}', x + pad, 40, 7, 2.6, t['red'] if i == 0 else t['ink'])
        b.append(m)
        b.append(text(x + pad, 148, title, 25, t['ink']))
        for j, ln in enumerate(wrap(body, 19, cw - 2 * pad)):
            b.append(text(x + pad, 194 + j * 28, ln, 19, t['muted']))
    alt = 'Como trabalho. ' + ' '.join(f'{a}: {v}' for a, v in FILOSOFIA)
    return svg(W, h, ''.join(b), 'g', alt)


CONTACTOS = [('email', 'Email', 'ruifrcosta@gmail.com'), ('linkedin', 'LinkedIn', 'in/ruifrcosta'),
             ('portfolio', 'Portfólio', 'ruifrcosta-site.vercel.app'), ('github', 'GitHub', 'ruifrcosta')]


def contacto_chip(t, k, name, sub):
    h = 76
    w = int(max(tw(name, 20), tw(sub.upper(), 13, 'm', 1.2)) + 116)
    b = [f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{h / 2}" fill="{t["card"]}" stroke="{t["line"]}"/>',
         f'<circle cx="30" cy="{h / 2}" r="5" fill="{t["red"]}"/>',
         text(48, 34, name, 20, t['ink']), text(48, 56, sub.upper(), 13, t['muted'], 'm', spacing=1.2),
         f'<path d="M{w - 42} {h / 2 + 7} l14 -14 m-10 0 h10 v10" fill="none" stroke="{t["ink"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>']
    return svg(w, h, ''.join(b), 'gm', f'{name}: {sub}')


def contacto(t, k):
    h = 230
    b = [card(0, 0, W, h, t, 32), dotgrid(W - 420, 14, 406, h - 28, 22, t['grid'])]
    m, _ = matrix('FALA COMIGO', 48, 54, 8, 3, t['ink'], cls='in')
    b.append(m)
    b.append(f'<circle class="pulse" cx="{48 + mwidth("FALA COMIGO", 8) + 26}" cy="{54 + 48}" r="6" fill="{t["red"]}"/>')
    for i, ln in enumerate(wrap('Estou sempre aberto a novos projectos, desafios e oportunidades de colaboração.', 22, 700)):
        b.append(text(48, 154 + i * 32, ln, 22, t['muted']))
    return svg(W, h, ''.join(b), 'g', 'Fala comigo. Estou sempre aberto a novos projectos, desafios e oportunidades de colaboração.')


def rodape(t, k):
    h = 90
    b = [dotgrid(0, 0, W, 40, 20, t['dim'], 1.6)]
    b.append(f'<circle class="pulse" cx="{W / 2}" cy="20" r="5" fill="{t["red"]}"/>')
    b.append(label(W / 2, 76, 'Rui Costa, FDAIE, Luanda', t, 'middle'))
    return svg(W, h, ''.join(b), 'm', 'Rui Costa, FDAIE, Luanda')


ECOSSISTEMA = [
    ('FDAIE OS', 'Sistema operativo móvel leve e agêntico, em preparação a partir do NOTHING.'),
    ('FDE/AI', 'Marca de roupa streetwear Forward Deployed AI Engineering.'),
    ('SANARA', 'Plataforma de saúde para instituições.'),
    ('Kilamba', 'Comércio local e entregas de proximidade na Centralidade do Kilamba.'),
    ('Gateway WhatsApp', 'Liga contas WhatsApp a sites de clientes por código QR.'),
    ('OpenBot Local', 'Fork do OpenBot que corre sem dependências externas, com modelo local.'),
    ('Jarvis', 'PMO pessoal e gestão de portefólio de projectos.'),
    ('OSAM', 'Os à Medida, empresa de tecnologia concebida para a realidade de cada negócio.'),
]


def ecossistema(t, k):
    gap, pad = 20, 32
    cw = (W - gap) / 2
    th = 150
    rows = (len(ECOSSISTEMA) + 1) // 2
    top = 70
    b = [label(0, 30, 'Em construção', t), label(W, 30, f'{len(ECOSSISTEMA):02d} projectos', t, 'end', t['ink'])]
    for i, (nome, desc) in enumerate(ECOSSISTEMA):
        x = (i % 2) * (cw + gap)
        y = top + (i // 2) * (th + gap)
        b.append(card(x, y, cw, th, t, 26))
        b.append(f'<circle cx="{x + pad + 5}" cy="{y + 46}" r="5" fill="{t["red"] if i == 0 else t["dim"]}"/>')
        b.append(text(x + pad + 22, y + 54, nome, 24, t['ink']))
        for j, ln in enumerate(wrap(desc, 18, cw - 2 * pad)[:2]):
            b.append(text(x + pad, y + 94 + j * 26, ln, 18, t['muted']))
    h = top + rows * th + (rows - 1) * gap
    alt = 'Outros projectos em construção. ' + ' '.join(f'{a}: {d}' for a, d in ECOSSISTEMA)
    return svg(W, int(h), ''.join(b), 'gm', alt)


def estaticos(out):
    out.mkdir(parents=True, exist_ok=True)
    for k, t in TH.items():
        (out / f'cabecalho-{k}.svg').write_text(cabecalho(t, k), encoding='utf-8')
        for i, (slug, s) in enumerate(SECCOES, 1):
            (out / f'titulo-{slug}-{k}.svg').write_text(titulo(t, i, s), encoding='utf-8')
        for name, fn in [('sobre', sobre), ('stack', stack), ('filosofia', filosofia), ('contacto', contacto),
                         ('rodape', rodape), ('ecossistema', ecossistema)]:
            (out / f'{name}-{k}.svg').write_text(fn(t, k), encoding='utf-8')
        for slug, name, sub in CONTACTOS:
            (out / f'chip-{slug}-{k}.svg').write_text(contacto_chip(t, k, name, sub), encoding='utf-8')


# ---------------------------------------------------------------- dinâmicos

QUERY = """query($login:String!){user(login:$login){createdAt followers{totalCount}
repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false){totalCount nodes{name stargazerCount
licenseInfo{spdxId} primaryLanguage{name} languages(first:12,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch():
    token = os.environ['GITHUB_TOKEN']
    req = urllib.request.Request('https://api.github.com/graphql',
                                 data=json.dumps({'query': QUERY, 'variables': {'login': LOGIN}}).encode(),
                                 headers={'Authorization': f'bearer {token}', 'User-Agent': 'perfil-ponto'})
    data = json.load(urllib.request.urlopen(req, timeout=60))
    if 'errors' in data:
        raise SystemExit(json.dumps(data['errors']))
    return data['data']['user']


def analisar(u):
    days = [d for w in u['contributionsCollection']['contributionCalendar']['weeks'] for d in w['contributionDays']]
    best = cur = run = 0
    for d in days:
        run = run + 1 if d['contributionCount'] else 0
        best = max(best, run)
    seq = days[:-1] if days and not days[-1]['contributionCount'] else days
    for d in reversed(seq):
        if not d['contributionCount']:
            break
        cur += 1
    repos = u['repositories']['nodes']
    langs = {}
    for r in repos:
        for e in r['languages']['edges']:
            langs[e['node']['name']] = langs.get(e['node']['name'], 0) + e['size']
    created = dt.date.fromisoformat(u['createdAt'][:10])
    return dict(days=days, total=u['contributionsCollection']['contributionCalendar']['totalContributions'],
                cur=cur, best=best, repos=u['repositories']['totalCount'], stars=sum(r['stargazerCount'] for r in repos),
                followers=u['followers']['totalCount'], langs=sorted(langs.items(), key=lambda x: -x[1]),
                years=max((dt.date.today() - created).days // 365, 0), byname={r['name']: r for r in repos})


def fmt(n):
    return f'{n:,}'.replace(',', '.')


def estatisticas(t, k, a):
    gap = 20
    lw = 560
    h1 = 300
    b = [card(0, 0, lw, h1, t, 28), label(36, 56, 'Contribuições no último ano', t)]
    m, _ = matrix(fmt(a['total']), 36, 104, 13, 4.8, t['ink'], cls='in')
    b.append(m)
    week = [sum(d['contributionCount'] for d in a['days'][i:i + 7]) for i in range(0, len(a['days']), 7)][-26:]
    mx = max(week) or 1
    for i, v in enumerate(week):
        bh = max(4, v / mx * 52)
        b.append(f'<rect x="{36 + i * 19}" y="{h1 - 40 - bh:.1f}" width="9" height="{bh:.1f}" rx="4.5" '
                 f'fill="{t["red"] if i == len(week) - 1 else t["dim"]}"/>')
    b.append(label(lw - 36, 56, '26 semanas', t, 'end'))
    tiles = [('Sequência actual', a['cur'], 'dias'), ('Maior sequência', a['best'], 'dias'),
             ('Repositórios públicos', a['repos'], 'activos'), ('Estrelas recebidas', a['stars'], 'total')]
    tw_ = (W - lw - 2 * gap) / 2
    th_ = (h1 - gap) / 2
    for i, (lab, val, unit) in enumerate(tiles):
        x = lw + gap + (i % 2) * (tw_ + gap)
        y = (i // 2) * (th_ + gap)
        b.append(card(x, y, tw_, th_, t, 24))
        b.append(label(x + 28, y + 44, lab, t))
        m, mw = matrix(fmt(val), x + 28, y + 70, 7, 2.6, t['red'] if i == 0 and val else t['ink'])
        b.append(m)
        b.append(label(x + 28 + mw + 16, y + 112, unit, t))
    y2 = h1 + gap
    h2 = 190
    b.append(card(0, y2, W, h2, t, 28))
    b.append(label(36, y2 + 54, 'Linguagens nos repositórios públicos', t))
    total = sum(v for _, v in a['langs']) or 1
    top = a['langs'][:5]
    rest = total - sum(v for _, v in top)
    segs = top + ([('Outras', rest)] if rest > 0 else [])
    shades = [t['ink'], t['red'], t['muted'], t['dim'], t['line'], t['soft']]
    ncell, x0, cell = 96, 36, (W - 72) / 96
    idx = 0
    acc = 0
    for si, (name, v) in enumerate(segs):
        n = round((acc + v) / total * ncell) - round(acc / total * ncell)
        for _ in range(n):
            b.append(f'<circle cx="{x0 + idx * cell + cell / 2:.1f}" cy="{y2 + 92}" r="4.2" fill="{shades[si]}"/>')
            idx += 1
        acc += v
    lx = 36
    for si, (name, v) in enumerate(segs):
        pct = f'{v / total * 100:.1f}'.replace('.', ',') + '%'
        b.append(f'<circle cx="{lx + 6}" cy="{y2 + 144}" r="6" fill="{shades[si]}" stroke="{t["line"]}"/>')
        b.append(text(lx + 22, y2 + 151, name, 19, t['ink']))
        nx = lx + 22 + tw(name, 19) + 10
        b.append(text(nx, y2 + 151, pct, 15, t['muted'], 'm'))
        lx = nx + tw(pct, 15, 'm') + 34
    h = y2 + h2
    alt = (f'Estatísticas públicas no GitHub: {a["total"]} contribuições no último ano, sequência actual de {a["cur"]} dias, '
           f'maior sequência de {a["best"]} dias, {a["repos"]} repositórios públicos, {a["stars"]} estrelas. Linguagens: '
           + ', '.join(f'{n} {v / total * 100:.0f}%' for n, v in segs) + '.')
    return svg(W, h, ''.join(b), 'gm', alt)


TIERS = [('Contribuições', 'total', [50, 250, 500, 1000, 2500]), ('Repositórios', 'repos', [1, 3, 10, 25, 50]),
         ('Estrelas', 'stars', [1, 10, 50, 100, 500]), ('Seguidores', 'followers', [1, 10, 50, 100, 500]),
         ('Maior sequência', 'best', [3, 7, 30, 100, 365]), ('Anos no GitHub', 'years', [1, 2, 3, 5, 10])]


def marcos(t, k, a):
    gap = 20
    cw = (W - 5 * gap) / 6
    h = 300
    b = []
    for i, (lab, key, tiers) in enumerate(TIERS):
        v = a[key]
        lvl = sum(1 for x in tiers if v >= x)
        prev = tiers[lvl - 1] if lvl else 0
        nxt = tiers[lvl] if lvl < len(tiers) else None
        frac = 1 if nxt is None else (v - prev) / (nxt - prev)
        x = i * (cw + gap)
        b.append(card(x, 0, cw, h, t, 26))
        cx, cy, R = x + cw / 2, 118, 62
        n = 36
        lit = round(frac * n)
        for j in range(n):
            ang = -math.pi / 2 + j / n * 2 * math.pi
            on = j < lit
            col = t['ink'] if on else t['off']
            if on and j == lit - 1 and nxt is not None:
                col = t['red']
            b.append(f'<circle cx="{cx + R * math.cos(ang):.1f}" cy="{cy + R * math.sin(ang):.1f}" r="3.4" fill="{col}"/>')
        s = fmt(v)
        units = max(mwidth(s, 1), 1)
        pitch = min(5.4, 84 / units)
        m, mw = matrix(s, cx - mwidth(s, pitch) / 2, cy - 3 * pitch, pitch, pitch * .38, t['ink'])
        b.append(m)
        b.append(text(cx, 228, lab, 18, t['ink'], anchor='middle'))
        b.append(label(cx, 262, f'nível {lvl} de 5', t, 'middle', t['red'] if lvl == 5 else None))
    alt = 'Marcos: ' + ', '.join(f'{lab} {a[key]}' for lab, key, _ in TIERS) + '.'
    return svg(W, h, ''.join(b), 'gm', alt)


MESES = ['JAN', 'FEV', 'MAR', 'ABR', 'MAI', 'JUN', 'JUL', 'AGO', 'SET', 'OUT', 'NOV', 'DEZ']


def contribuicoes(t, k, a):
    days = a['days']
    weeks = [days[i:i + 7] for i in range(0, len(days), 7)]
    pad = 40
    pitch = (W - 2 * pad - 40) / max(len(weeks), 1)
    r = pitch * .34
    top = 96
    h1 = top + 7 * pitch + 92
    vals = sorted(d['contributionCount'] for d in days if d['contributionCount'])
    q = [vals[int(len(vals) * p)] if vals else 1 for p in (.25, .5, .8)]
    b = [card(0, 0, W, h1, t, 28), label(pad, 56, 'Últimos 12 meses', t)]
    seen = set()
    for wi, wk in enumerate(weeks):
        for di, d in enumerate(wk):
            c = d['contributionCount']
            if not c:
                col = t['off']
            elif c < q[0]:
                col = t['dim']
            elif c < q[1]:
                col = t['muted']
            elif c < q[2]:
                col = t['ink']
            else:
                col = t['red']
            b.append(f'<circle cx="{pad + 40 + wi * pitch + pitch / 2:.1f}" cy="{top + di * pitch + pitch / 2:.1f}" r="{r:.1f}" fill="{col}"/>')
        mo = wk[0]['date'][5:7]
        if mo not in seen and wk[0]['date'][8:10] <= '07':
            seen.add(mo)
            b.append(label(pad + 40 + wi * pitch, h1 - 40, MESES[int(mo) - 1], t))
    for di, nm in [(1, 'SEG'), (3, 'QUA'), (5, 'SEX')]:
        b.append(text(pad, top + di * pitch + pitch / 2 + 5, nm, 13, t['muted'], 'm', spacing=1.2))
    lx = W - pad - 5 * 26 - tw('MAIS', 15, 'm', 1.6) - 14
    b.append(label(lx - 12, 56, 'Menos', t, 'end'))
    for i, col in enumerate([t['off'], t['dim'], t['muted'], t['ink'], t['red']]):
        b.append(f'<circle cx="{lx + 10 + i * 26}" cy="51" r="{r:.1f}" fill="{col}"/>')
    b.append(label(lx + 5 * 26 + 6, 56, 'Mais', t))
    # actividade dos últimos 30 dias
    y2 = h1 + 20
    h2 = 260
    last = days[-30:]
    mx = max((d['contributionCount'] for d in last), default=0) or 1
    b.append(card(0, y2, W, h2, t, 28))
    b.append(label(pad, y2 + 56, 'Actividade, últimos 30 dias', t))
    b.append(label(W - pad, y2 + 56, f'máximo {mx} por dia', t, 'end'))
    gx0, gx1, gy0, gy1 = pad, W - pad, y2 + 90, y2 + h2 - 44
    for j in range(5):
        yy = gy1 - j * (gy1 - gy0) / 4
        b.append(f'<line x1="{gx0}" y1="{yy:.1f}" x2="{gx1}" y2="{yy:.1f}" stroke="{t["soft"]}" stroke-dasharray="2 8" stroke-linecap="round"/>')
    pts = []
    for i, d in enumerate(last):
        xx = gx0 + i * (gx1 - gx0) / max(len(last) - 1, 1)
        yy = gy1 - d['contributionCount'] / mx * (gy1 - gy0)
        pts.append((xx, yy))
    b.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{t["red"]}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>')
    for i, (xx, yy) in enumerate(pts):
        b.append(f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="{5 if i == len(pts) - 1 else 3.4}" fill="{t["red"] if i == len(pts) - 1 else t["ink"]}"/>')
    b.append(label(gx0, y2 + h2 - 14, last[0]['date'][8:10] + '/' + last[0]['date'][5:7] if last else '', t))
    b.append(label(gx1, y2 + h2 - 14, 'hoje', t, 'end'))
    h = y2 + h2
    return svg(W, h, ''.join(b), 'm', f'Contribuições públicas nos últimos 12 meses: {a["total"]}. Gráfico de actividade dos últimos 30 dias.')


PROJECTOS = {
    'Nothing_to_do_rc': dict(nome='NOTHING', tag='Primeiro projecto open source',
                             desc='Launcher Android com 21 apps próprias e o FDAIE, um assistente de IA que corre no telefone com modelo local, planeia os passos e usa as apps com confirmação do utilizador.',
                             chips=['Expo', 'React Native', 'TypeScript', 'Kotlin', 'llama.cpp']),
    'OMEGA-SKILL': dict(nome='OMEGA', tag='Engenharia com agentes',
                        desc='Skill que estrutura fluxos de engenharia de software com referências técnicas, agentes especializados, memória de projecto e documentação persistente.',
                        chips=['Arquitectura', 'Agentes', 'Documentação']),
    'organizational-orchestrator': dict(nome='ORCHESTRATOR', tag='Em desenvolvimento',
                                        desc='Plugin que organiza agentes como uma empresa: faixas paralelas, portões com prova, painel e decisões humanas.',
                                        chips=['Python', 'Agentes', 'Orquestração']),
}


def projecto(t, k, repo, a, wide):
    p = PROJECTOS[repo]
    info = a['byname'].get(repo, {})
    w = W if wide else (W - 20) // 2
    pad = 40
    desc = wrap(p['desc'], 21 if wide else 19, (w - 2 * pad) if not wide else 640)
    chips_w = w - 2 * pad if not wide else 420
    c, chh = flow_chips(p['chips'], 0, 0, chips_w, t, gap=8, h=38, size=16)
    pitch = 9 if wide else 6.4
    if wide:
        h = max(150 + 7 * pitch + len(desc) * 30 + 60, 420)
    else:
        h = 120 + 7 * pitch + 50 + 4 * 28 + 10 + 38 + 110
    b = [card(0, 0, w, h, t, 30)]
    if wide:
        b.append(dotgrid(w - 470, 14, 456, h - 28, 22, t['grid']))
    tag_col = t['red'] if wide else t['muted']
    b.append(f'<circle cx="{pad + 6}" cy="{pad + 22}" r="6" fill="{tag_col}"{" class=" + chr(34) + "pulse" + chr(34) if wide else ""}/>')
    b.append(label(pad + 24, pad + 27, p['tag'], t, color=t['red'] if wide else None))
    b.append(f'<path d="M{w - pad - 18} {pad + 30} l16 -16 m-12 0 h12 v12" fill="none" stroke="{t["ink"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    ty = pad + 66
    m, _ = matrix(p['nome'], pad, ty, pitch, pitch * .37, t['ink'], cls='in')
    b.append(m)
    y = ty + 7 * pitch + 50
    for i, ln in enumerate(desc):
        b.append(text(pad, y + i * (30 if wide else 28), ln, 21 if wide else 19, t['muted']))
    y += len(desc) * (30 if wide else 28) + 10
    if wide:
        b.append(f'<g transform="translate({w - pad - 420},{ty + 4})">{c}</g>')
    else:
        b.append(f'<g transform="translate({pad},{y})">{c}</g>')
    lang = (info.get('primaryLanguage') or {}).get('name') or '-'
    lic = (info.get('licenseInfo') or {}).get('spdxId') or 'sem licença'
    if lic == 'NOASSERTION':
        lic = 'licença própria'
    stars = info.get('stargazerCount', 0)
    meta = [lang] + ([lic] if info.get('licenseInfo') else []) + [f'{stars} estrela' + ('' if stars == 1 else 's')]
    mx = pad
    my = h - pad
    b.append(f'<line x1="{pad}" y1="{my - 44}" x2="{w - pad}" y2="{my - 44}" stroke="{t["line"]}"/>')
    for i, val in enumerate(meta):
        b.append(f'<circle cx="{mx + 5}" cy="{my - 6}" r="5" fill="{t["red"] if i == 0 else t["dim"]}"/>')
        b.append(text(mx + 20, my, val, 18, t['ink']))
        mx += 20 + tw(val, 18) + 32
    alt = f'{p["nome"]}. {p["tag"]}. {p["desc"]} Linguagem: {lang}. Licença: {lic}. Estrelas: {stars}.'
    return svg(w, h, ''.join(b), 'gm', alt)


def dinamicos(out, dados=None):
    out.mkdir(parents=True, exist_ok=True)
    u = json.loads(Path(dados).read_text()) if dados else fetch()
    a = analisar(u)
    for k, t in TH.items():
        (out / f'estatisticas-{k}.svg').write_text(estatisticas(t, k, a), encoding='utf-8')
        (out / f'marcos-{k}.svg').write_text(marcos(t, k, a), encoding='utf-8')
        (out / f'contribuicoes-{k}.svg').write_text(contribuicoes(t, k, a), encoding='utf-8')
        for repo in PROJECTOS:
            wide = repo == 'Nothing_to_do_rc'
            (out / f'projecto-{repo.lower()}-{k}.svg').write_text(projecto(t, k, repo, a, wide), encoding='utf-8')


if __name__ == '__main__':
    mode, dest = sys.argv[1], Path(sys.argv[2])
    if mode == 'estaticos':
        estaticos(dest)
    else:
        dinamicos(dest, sys.argv[3] if len(sys.argv) > 3 else None)
