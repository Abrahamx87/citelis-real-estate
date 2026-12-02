#!/usr/bin/env python3
"""Convierte el borrador `informe.md` a `informe.tex` (XeLaTeX), sin cambiar el contenido.

Uso (desde la carpeta informe-citelis):
    python herramientas/md2latex.py informe.md informe.tex
    latexmk -xelatex -outdir=build informe.tex     (o xelatex dos veces)

Cubre el subconjunto de Markdown que usa el borrador: títulos #..####, párrafos,
**negritas**, *cursivas*, `código`, URLs, listas (anidadas, con bloques de código dentro),
tablas con barras, citas (>), bloques ``` e imágenes seguidas de un pie *Figura N. ...*.
Las marcas [PENDIENTE: ...] se resaltan en color. La portada sale de lo que está antes de
"## Índice" y el índice se genera con \\tableofcontents.
"""
import math
import re
import sys

# ---------------------------------------------------------------- en línea

LATEX_ESC = {'\\': r'\textbackslash{}', '&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#',
             '_': r'\_', '{': r'\{', '}': r'\}', '~': r'\textasciitilde{}',
             '^': r'\textasciicircum{}'}
SYMS = {'→': r'\ensuremath{\rightarrow}', '↔': r'\ensuremath{\leftrightarrow}',
        '×': r'\ensuremath{\times}', '▶': r'\ensuremath{\blacktriangleright}',
        '≈': r'\ensuremath{\approx}', '≥': r'\ensuremath{\geq}', '≤': r'\ensuremath{\leq}'}


def esc(s):
    return ''.join(LATEX_ESC.get(ch, ch) for ch in s)


def code_inline(s):
    """`código` -> \\code{...}; en cadenas largas permite cortar después de / . - _ :"""
    breakable = len(s) > 18
    out = []
    for ch in s:
        out.append(LATEX_ESC.get(ch, ch))
        if breakable and ch in '/._-:=,@':
            out.append(r'\allowbreak{}')
    return r'\code{' + ''.join(out) + '}'


def url_tex(u):
    return r'\url{' + u.replace('%', r'\%').replace('#', r'\#') + '}'


def inline(s, heading=False):
    ph = []

    def keep(latex):
        ph.append(latex)
        return '\x00%d\x00' % (len(ph) - 1)

    def code_rep(m):
        lat = code_inline(m.group(1))
        if heading:
            lat = r'\texorpdfstring{' + lat + '}{' + esc(m.group(1)) + '}'
        return keep(lat)

    s = re.sub(r'`([^`]+)`', code_rep, s)
    s = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)',
               lambda m: keep(r'\href{' + m.group(2).replace('%', r'\%').replace('#', r'\#')
                              + '}{' + inline(m.group(1)) + '}'), s)

    def bare_url(m):
        u = m.group(0)
        tail = ''
        while u and u[-1] in '.,;:':
            tail = u[-1] + tail
            u = u[:-1]
        return keep(url_tex(u)) + tail

    s = re.sub(r'https?://[^\s)|]+', bare_url, s)
    s = esc(s)
    for k, v in SYMS.items():
        s = s.replace(k, v)
    s = re.sub(r'"([^"\s][^"]*?)"', '“\\1”', s)  # comillas tipográficas
    s = re.sub(r'\[PENDIENTE(\]|:[^\]]*\])',
               lambda m: r'\pendiente{PENDIENTE' + m.group(1)[:-1] + '}', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'\\textbf{\1}', s)
    s = re.sub(r'(?<![*\w])\*(?=\S)(.+?)(?<=\S)\*(?![*\w])', r'\\emph{\1}', s)
    while '\x00' in s:
        s = re.sub('\x00(\\d+)\x00', lambda m: ph[int(m.group(1))], s)
    return s


# ---------------------------------------------------------------- tablas

def split_row(line):
    line = line.strip()
    if line.startswith('|'):
        line = line[1:]
    if line.endswith('|') and not line.endswith('\\|'):
        line = line[:-1]
    return [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', line)]


def is_sep(cells):
    return all(re.fullmatch(r':?-{2,}:?', c) for c in cells if c) and any(cells)


def plain(c):
    return re.sub(r'[*`]', '', c)


def min_word(cell, header=False):
    """Ancho mínimo (en caracteres) que necesita una celda: la palabra más larga que no se
    puede cortar. Las palabras normales se pueden dividir con guiones; el código largo se
    corta en / . - _ : (como code_inline) y el código corto no se corta."""
    widths = []
    for k, part in enumerate(re.split(r'`([^`]*)`', cell)):
        if k % 2:  # código
            segs = re.split(r'[/._\-:=,@ ]', part) if len(part) > 18 else part.split(' ')
            widths += [len(s) + 1 for s in segs]
        else:
            for w in plain(part).split():
                if re.search(r'[\d/.@]|[A-Z]{2}', w):  # IPs, versiones, siglas: no se dividen
                    widths.append(max(len(x) for x in re.split(r'(?<=-)', w)) + 1)
                else:  # palabra normal: puede dividirse con guion (o en su guion propio)
                    widths.append(min(max(len(x) for x in w.split('-')), 10) + 1.5)
    w = max(widths, default=3)
    return w * (1.1 if header else 1.0)


def col_spec(rows, size_chars):
    """Reparte el ancho: cada columna recibe al menos su palabra más larga y el resto se
    reparte según cuánto texto le falta para caber en una línea."""
    n = len(rows[0])
    natural = [max(len(plain(r[i])) * (1.1 if k == 0 else 1.0) for k, r in enumerate(rows))
               for i in range(n)]
    for i in range(n):  # columna vacía de una plantilla: espacio para escribir
        if len(rows) > 1 and all(not r[i].strip() for r in rows[1:]):
            natural[i] = 70
    minimum = [max(min_word(r[i], k == 0) for k, r in enumerate(rows)) for i in range(n)]
    fixed = [i for i in range(n) if natural[i] <= 5]  # columnas como "#", "R#", "ID"
    avail = size_chars - 2.4 * n - sum(natural[i] for i in fixed)
    xs = [i for i in range(n) if i not in fixed]
    if not xs:
        xs, fixed = [max(range(n), key=lambda k: natural[k])], [k for k in fixed]
        fixed.remove(xs[0])
    w = {i: min(minimum[i], natural[i]) for i in xs}
    left = avail - sum(w.values())
    open_ = [i for i in xs if natural[i] > w[i]]
    while left > 0.01 and open_:
        demand = sum(natural[i] - w[i] for i in open_)
        share = {i: left * (natural[i] - w[i]) / demand for i in open_}
        left = 0
        for i in list(open_):
            if w[i] + share[i] >= natural[i]:
                left += w[i] + share[i] - natural[i]
                w[i] = natural[i]
                open_.remove(i)
            else:
                w[i] += share[i]
    tot = sum(w.values())
    cols = []
    for i in range(n):
        if i in fixed:
            cols.append(r'>{\raggedright\arraybackslash}l')
        else:
            cols.append(r'>{\raggedright\arraybackslash\hspace{0pt}\hsize=%.3f\hsize'
                        r'\linewidth=\hsize}X' % (w[i] * len(xs) / tot))
    return ''.join(cols)


def table(lines, long=True):
    rows = [split_row(l) for l in lines]
    rows = [r for r in rows if not is_sep(r)]
    n = max(len(r) for r in rows)
    rows = [r + [''] * (n - len(r)) for r in rows]
    size, chars = (r'\footnotesize', 100) if n >= 7 else (r'\small', 90)
    spec = col_spec(rows, chars)
    head = ' & '.join(r'\textbf{' + inline(c) + '}' for c in rows[0]) + r' \\'
    body = '\n'.join(' & '.join(inline(c) for c in r) + r' \\' for r in rows[1:])
    if not long:
        return ('\\begingroup' + size + '\n\\begin{tabularx}{\\linewidth}{' + spec + '}\n'
                '\\toprule\n\\rowcolor{tablehead}' + head + '\n\\midrule\n'
                + body + '\n\\bottomrule\n\\end{tabularx}\n\\endgroup')
    return ('\\begingroup' + size + '\n\\begin{xltabular}{\\linewidth}{' + spec + '}\n'
            '\\toprule\n\\rowcolor{tablehead}' + head + '\n\\midrule\n\\endfirsthead\n'
            '\\toprule\n\\rowcolor{tablehead}' + head + '\n\\midrule\n\\endhead\n'
            + body + '\n\\bottomrule\n\\end{xltabular}\n\\endgroup')


# ---------------------------------------------------------------- bloques

LIST_RE = re.compile(r'^(\s*)([-*+]|\d+[.)])\s+(.*)$')
FIG_CAPTION_RE = re.compile(r'^\*Figura\s+\d+\.\s*(.*)\*$')


def indent(l):
    return len(l) - len(l.lstrip(' '))


def starts_block(l):
    s = l.strip()
    return (s.startswith('```') or s.startswith('|') or s.startswith('>') or s.startswith('![')
            or re.match(r'^#{1,6}\s', s) or LIST_RE.match(l)
            or re.fullmatch(r'(-{3,}|\*{3,}|_{3,})', s))


def verbatim(body):
    body = [b.replace('▶', '►') for b in body]
    return ('\\begin{Verbatim}[breaklines,breakanywhere,fontsize=\\small,frame=single,'
            'rulecolor=\\color{gray!45},framesep=2.5mm]\n' + '\n'.join(body) + '\n\\end{Verbatim}')


class State:
    section = 0
    subsection = 0


def heading(level, text):
    if level <= 2:
        m = re.match(r'^(\d+)\.\s+(.*)$', text)
        if m:
            State.section += 1
            State.subsection = 0
            if int(m.group(1)) != State.section:
                print('AVISO: sección %s numerada como %d' % (m.group(1), State.section),
                      file=sys.stderr)
            return '\\clearpage\n\\section{' + inline(m.group(2), True) + '}'
        return '\\section*{' + inline(text, True) + '}'
    if level == 3:
        m = re.match(r'^(\d+)\.(\d+)\s+(.*)$', text)
        if m:
            State.subsection += 1
            if (int(m.group(1)), int(m.group(2))) != (State.section, State.subsection):
                print('AVISO: subsección %s.%s numerada como %d.%d' % (
                    m.group(1), m.group(2), State.section, State.subsection), file=sys.stderr)
            return '\\subsection{' + inline(m.group(3), True) + '}'
        t = inline(text, True)
        return '\\subsection*{' + t + '}\n\\addcontentsline{toc}{subsection}{' + t + '}'
    return '\\subsubsection*{' + inline(text, True) + '}'


def paragraph(text):
    if re.fullmatch(r'\*\*[^*]+\*\*', text):
        return '\\etiqueta{' + inline(text[2:-2]) + '}'
    return inline(text)


def image(line, lines, i):
    m = re.match(r'^!\[([^\]]*)\]\(([^)]+)\)', line.strip())
    alt, path = m.group(1), m.group(2)
    short = re.sub(r'^Figura\s+\d+\.\s*', '', alt)
    caption = short
    j = i + 1
    while j < len(lines) and not lines[j].strip():
        j += 1
    if j < len(lines):
        c = FIG_CAPTION_RE.match(lines[j].strip())
        if c:
            caption = c.group(1)
            i = j
    path = re.sub(r'^figuras/', '', path)
    tex = ('\\begin{figure}[H]\n\\centering\n'
           '\\includegraphics[width=\\linewidth,height=0.45\\textheight,keepaspectratio]{'
           + path + '}\n\\caption[' + inline(short) + ']{' + inline(caption) + '}\n\\end{figure}')
    return tex, i + 1


def parse_list(lines, i):
    first = LIST_RE.match(lines[i])
    base = len(first.group(1))
    ordered = first.group(2)[0].isdigit()
    items = []
    n = len(lines)
    while i < n:
        if not lines[i].strip():  # línea vacía: ¿sigue la lista?
            k = i
            while k < n and not lines[k].strip():
                k += 1
            m2 = LIST_RE.match(lines[k]) if k < n else None
            if m2 and len(m2.group(1)) == base and m2.group(2)[0].isdigit() == ordered:
                i = k
            else:
                break
        m = LIST_RE.match(lines[i])
        if not m or len(m.group(1)) != base or m.group(2)[0].isdigit() != ordered:
            break
        c = m.start(3)
        item = [m.group(3)]
        j = i + 1
        while j < n:
            l = lines[j]
            if not l.strip():
                k = j
                while k < n and not lines[k].strip():
                    k += 1
                if k < n and indent(lines[k]) >= c:
                    item.append('')
                    j += 1
                    continue
                break
            if indent(l) >= c:
                item.append(l[c:])
            elif indent(l) > base and not LIST_RE.match(l):
                item.append(l.strip())
            elif lines[j - 1].strip() and not starts_block(l) and indent(l) <= base:
                item.append(l.strip())  # continuación perezosa
            else:
                break
            j += 1
        items.append(parse(item))
        i = j
    env = 'enumerate' if ordered else 'itemize'
    return i, ('\\begin{' + env + '}\n' + '\n'.join('\\item ' + it for it in items)
               + '\n\\end{' + env + '}')


def parse(lines):
    out, i, n = [], 0, len(lines)
    while i < n:
        line = lines[i]
        st = line.strip()
        if not st:
            i += 1
            continue
        if st.startswith('```'):
            ind = indent(line)
            body, j = [], i + 1
            while j < n and not lines[j].strip().startswith('```'):
                l = lines[j]
                body.append(l[ind:] if l[:ind].strip() == '' else l)
                j += 1
            out.append(verbatim(body))
            i = j + 1
            continue
        m = re.match(r'^(#{1,6})\s+(.*)$', st)
        if m:
            out.append(heading(len(m.group(1)), m.group(2)))
            i += 1
            continue
        if re.fullmatch(r'(-{3,}|\*{3,}|_{3,})', st):
            i += 1
            continue
        if st.startswith('|'):
            rows = []
            while i < n and lines[i].strip().startswith('|'):
                rows.append(lines[i])
                i += 1
            out.append(table(rows))
            continue
        if st.startswith('>'):
            q = []
            while i < n and lines[i].strip().startswith('>'):
                q.append(re.sub(r'^\s*>\s?', '', lines[i]))
                i += 1
            out.append('\\begin{nota}\n' + parse(q) + '\n\\end{nota}')
            continue
        if st.startswith('!['):
            tex, i = image(line, lines, i)
            out.append(tex)
            continue
        if LIST_RE.match(line):
            i, tex = parse_list(lines, i)
            out.append(tex)
            continue
        p = []
        while i < n and lines[i].strip() and (not p or not starts_block(lines[i])):
            p.append(lines[i].strip())
            i += 1
        out.append(paragraph(' '.join(p)))
    return '\n\n'.join(out)


# ---------------------------------------------------------------- portada

def portada(lines):
    title = next(l[2:].strip() for l in lines if l.startswith('# '))
    subtitle = next((l[3:].strip() for l in lines if l.startswith('## ')), '')
    t_main, _, t_sub = title.partition(' — ')
    tables, cur, note = [], [], []
    for l in lines:
        if l.strip().startswith('|'):
            cur.append(l)
        else:
            if cur:
                tables.append(cur)
                cur = []
            if l.strip().startswith('>'):
                note.append(re.sub(r'^\s*>\s?', '', l))
    if cur:
        tables.append(cur)
    info = [r for r in (split_row(l) for l in tables[0]) if not is_sep(r) and any(r)]
    kv = {plain(k): v for k, v in info}
    inst = kv.pop('Institución', '')
    prog = kv.pop('Programa / grupo', '')
    version = plain(kv.get('Versión', ''))
    info_rows = '\n'.join(r'\textbf{' + inline(k) + '} & ' + inline(v) + r' \\[3pt]'
                          for k, v in kv.items())
    team = table(tables[1], long=False) if len(tables) > 1 else ''
    tex = ('\\begin{titlepage}\n\\centering\n'
           '{\\large\\scshape ' + inline(inst) + '\\par}\n\\vspace{2pt}\n'
           '{\\normalsize ' + inline(prog) + '\\par}\n\\vspace{1.1cm}\n'
           '{\\color{accent}\\rule{\\linewidth}{1.2pt}\\par}\\vspace{0.6cm}\n'
           '{\\Huge\\bfseries\\color{accent} ' + inline(t_main) + '\\par}\\vspace{0.35cm}\n'
           '{\\LARGE ' + inline(t_sub) + '\\par}\\vspace{0.6cm}\n'
           '{\\Large\\itshape ' + inline(subtitle) + '\\par}\\vspace{0.6cm}\n'
           '{\\color{accent}\\rule{\\linewidth}{1.2pt}\\par}\\vspace{0.5cm}\n'
           '{\\large Informe técnico del proyecto\\par}\n\\vfill\n\\raggedright\n'
           '\\begin{tabularx}{\\linewidth}{@{}>{\\raggedright\\arraybackslash}p{4.3cm}'
           '>{\\raggedright\\arraybackslash}X@{}}\n' + info_rows + '\n\\end{tabularx}\n\n'
           '\\vspace{0.9cm}\n{\\large\\bfseries\\color{accent} Equipo (área de TI simulada)\\par}'
           '\\vspace{6pt}\n' + team + '\n\\vfill\n\\end{titlepage}\n')
    nota = ''
    if note:
        nota = '\\begin{nota}\n' + parse(note) + '\n\\end{nota}\n'
    return tex, nota, version, inline(t_main), inline(subtitle)


# ---------------------------------------------------------------- documento

PREAMBLE = r"""\documentclass[11pt,letterpaper]{article}
\usepackage{amssymb}
\usepackage{fontspec}
\usepackage[spanish,es-noshorthands,es-tabla,es-nodecimaldot]{babel}
\setmonofont[Scale=0.86,HyphenChar=None]{Consolas}
\usepackage[margin=2.3cm,headheight=15pt]{geometry}
\usepackage{microtype}
\usepackage[table]{xcolor}
\usepackage{graphicx,float,array,booktabs,tabularx,xltabular,enumitem,fancyhdr,titlesec,caption,fvextra}
\usepackage{tcolorbox}
\tcbuselibrary{breakable}
\usepackage{hyperref}
\usepackage{bookmark}

\definecolor{accent}{HTML}{1F3A5F}
\definecolor{tablehead}{HTML}{E4EAF2}
\definecolor{pendcolor}{HTML}{B45309}
\definecolor{codecolor}{HTML}{1F3A5F}

\hypersetup{colorlinks=true,linkcolor=accent,urlcolor=accent,citecolor=accent,
  pdftitle={@@PDFTITLE@@},pdfsubject={Proyecto Unidad 4},pdfauthor={Equipo Citelis Real Estate}}
\urlstyle{tt}
\expandafter\def\expandafter\UrlBreaks\expandafter{\UrlBreaks\do\-}
\Urlmuskip=0mu plus 1mu
\setlength{\emergencystretch}{2.5em}
\graphicspath{{figuras/}}

\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt plus 1pt}
\setlength{\aboverulesep}{0pt}
\setlength{\belowrulesep}{0pt}
\setlength{\extrarowheight}{2.5pt}
\renewcommand{\arraystretch}{1.18}
\setlength{\LTpre}{6pt}
\setlength{\LTpost}{8pt}
\setlist{itemsep=2pt,topsep=3pt,parsep=2pt}

\titleformat{\section}{\Large\bfseries\color{accent}}{\thesection.}{0.6em}{}
\titleformat{\subsection}{\large\bfseries\color{accent}}{\thesubsection}{0.6em}{}
\titleformat{\subsubsection}{\normalsize\bfseries\color{accent}}{\thesubsubsection}{0.6em}{}
\titlespacing*{\section}{0pt}{4pt}{10pt}
\titlespacing*{\subsection}{0pt}{14pt}{6pt}

\captionsetup{font=small,labelfont={bf,color=accent},margin=0.6cm}

\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\small\color{gray}@@HEADER@@}
\fancyhead[R]{\small\color{gray}\nouppercase{\leftmark}}
\fancyfoot[L]{\small\color{gray}@@VERSION@@}
\fancyfoot[R]{\small\color{gray}Página \thepage}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\sectionmark}[1]{\markboth{\thesection.\ #1}{}}

\makeatletter
\patchcmd{\l@section}{1.5em}{2.1em}{}{}
\makeatother
\DeclareRobustCommand{\code}[1]{\leavevmode{\ttfamily\color{codecolor}#1}}
\DeclareRobustCommand{\pendiente}[1]{\leavevmode{\color{pendcolor}\bfseries[#1]}}
\newcommand{\etiqueta}[1]{\par\smallskip{\bfseries\color{accent}#1}\par\nopagebreak[4]}
\newtcolorbox{nota}{breakable,colback=accent!4,colframe=accent!55,boxrule=0.6pt,arc=2pt,
  left=7pt,right=7pt,top=5pt,bottom=5pt,before skip=8pt,after skip=8pt}
"""


def main(src, dst):
    lines = open(src, encoding='utf-8').read().splitlines()
    try:
        idx = next(k for k, l in enumerate(lines) if re.match(r'^##\s+Índice', l))
        start = next(k for k, l in enumerate(lines) if re.match(r'^##\s+1\.\s', l))
    except StopIteration:
        sys.exit('No se encontraron "## Índice" y "## 1." en el Markdown')
    title_tex, nota, version, t_main, subtitle = portada(lines[:idx])
    body = parse(lines[start:])
    pre = (PREAMBLE.replace('@@PDFTITLE@@', re.sub(r'\\[a-z]+\{|[{}]', '', t_main) + ' — '
                            + re.sub(r'\\[a-z]+\{|[{}]', '', subtitle))
           .replace('@@HEADER@@', subtitle.replace('Caso de estudio: ', '') + ' · Proyecto Unidad 4')
           .replace('@@VERSION@@', esc(version)))
    doc = (pre + '\n\\begin{document}\n\n' + title_tex
           + '\\pagenumbering{roman}\n\\thispagestyle{plain}\n' + nota
           + '\\tableofcontents\n\\clearpage\n\\pagenumbering{arabic}\n\n'
           + body.replace('\\clearpage\n\\section', '\\section', 1)
           + '\n\n\\end{document}\n')
    with open(dst, 'w', encoding='utf-8', newline='\n') as f:
        f.write(doc)
    print('Escrito %s: %d secciones numeradas' % (dst, State.section))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'informe.md',
         sys.argv[2] if len(sys.argv) > 2 else 'informe.tex')
