#!/usr/bin/env python3
"""Write layer1-descriptions.tex, the source of ../docs/layer1-descriptions.pdf.

Run from this folder:  python3 build_layer1.py
Then:                  pdflatex layer1-descriptions.tex   (twice)
and move the PDF to ../docs/.

The portraits are read from layer1_narratives.json, which holds the text of
each region's portrait as four paragraphs, word for word as first published.
The one-word identities, the countries and the order come from
../data/identity_pca.json. The identity cluster is the expert assignment in
../data/regions.json, the one the Region Affinities tool shows; the model's own
partition in identity_pca.json differs from it for Nahe and Sonoma.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
IDENTITY = os.path.join(HERE, '..', 'data', 'identity_pca.json')
REGIONS = os.path.join(HERE, '..', 'data', 'regions.json')
NARRATIVES = os.path.join(HERE, 'layer1_narratives.json')
OUT = os.path.join(HERE, 'layer1-descriptions.tex')


def tex(s):
    """Escape running text for pdflatex."""
    s = s.replace('\\', r'\textbackslash{}')
    for a, b in (('&', r'\&'), ('%', r'\%'), ('$', r'\$'), ('#', r'\#'), ('_', r'\_')):
        s = s.replace(a, b)
    s = s.replace('~', r'\textasciitilde{}')
    s = s.replace('₂', r'\textsubscript{2}')
    s = s.replace('−', r'\textminus{}')
    s = re.sub(r'"([^"]*)"', r"``\1''", s)   # straight double quotes, in pairs
    return s


def main():
    by_name = {p['name']: p for p in json.load(open(NARRATIVES, encoding='utf-8'))}
    identity = json.load(open(IDENTITY, encoding='utf-8'))
    expert = {r['region']: r['cluster']
              for r in json.load(open(REGIONS, encoding='utf-8'))['regions']}

    rows = []
    for r in identity:
        p = by_name.get(r['name'])
        if p is None:
            sys.exit('no portrait for %s' % r['name'])
        if len(p['paragraphs']) != 4:
            sys.exit('a portrait is not four paragraphs: %s' % r['name'])
        p['epithet'], p['identity'] = r['metaphor'], expert[r['name']]
        rows.append((0 if r['world'] == 'Old' else 1, r['country'], r['name'], r, p))
    if len(by_name) != len(rows):
        sys.exit('a portrait has no region in the analysis data')
    rows.sort(key=lambda x: x[:3])
    n, countries = len(rows), len({x[1] for x in rows})

    L = []
    L.append(r'''\documentclass[11pt]{article}
\usepackage{vinotheca}
\usepackage{textcomp}
\usepackage{multicol}
\usepackage{fancyhdr}
\hypersetup{pdftitle={The Soul of Wine --- Region Profiles: Identity},pdfauthor={Vinotheca}}
\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0pt}
\fancyfoot[C]{\vinothecaFoot}
\fancyfoot[L]{\footnotesize\itshape The Soul of Wine}
\fancyfoot[R]{\footnotesize thevinotheca.com}
\emergencystretch=2em
\titlespacing*{\section}{0pt}{1.4em}{0.4em}
\titlespacing*{\subsection}{0pt}{1.1em}{0.1em}
\newcommand{\world}[1]{\clearpage{\LARGE\bfseries\color{vtwine} #1}\par\vspace{0.3em}\hrule\vspace{0.6em}}
\newcommand{\glancecountry}[1]{\par\vspace{0.55em}{\small\bfseries #1}\par}
\newcommand{\glance}[3]{{\footnotesize\hyperlink{#1}{#2}\dotfill\textit{#3}}\par}
\begin{document}
''')
    L.append(r'\vinothecaTitle{The Soul of Wine}{Region Profiles --- Identity}'
             r'{%d regions \textperiodcentered{} %d countries}' % (n, countries))
    L.append(r'''
\vspace{0.3em}\hrule\vspace{1em}

Portraits of the cultural character of each wine region, written without reference
to terroir, grape varieties, or winemaking technique, and organised by Old World and
New World, then by country. Each region carries the one word that names its identity in
\emph{The Soul of Wine}, and the identity cluster it belongs to. These portraits are
the foundation of the identity classification.

\section*{The regions at a glance}
{\setlength{\parskip}{0pt}\setlength{\columnsep}{1.6em}\raggedcolumns
\begin{multicols}{3}
''')
    # Three columns: the Old World over the first two, broken at the country
    # nearest its middle; the New World in the third.
    old = [x for x in rows if x[0] == 0]
    weight, seen, best = {}, 0, None
    for x in old:
        weight[x[1]] = weight.get(x[1], 1) + 1
    half = sum(weight.values()) / 2.0
    for c in dict.fromkeys(x[1] for x in old):
        if best is None and seen + weight[c] / 2.0 >= half:
            best = c
        seen += weight[c]
    world = country = None
    for w, c, name, r, p in rows:
        if w != world:
            world = w
            if w == 1:
                L.append(r'\columnbreak')
            L.append(r'{\bfseries %s}\par\vspace{0.1em}\hrule' % ('Old World' if w == 0 else 'New World'))
        if c != country:
            country = c
            if w == 0 and c == best:
                L.append(r'\columnbreak')
            L.append(r'\glancecountry{%s}' % tex(c))
        L.append(r'\glance{r%d}{%s}{%s}' % (r['num'], tex(name), tex(p['epithet'])))
    L.append(r'\end{multicols}}')

    world = country = None
    for w, c, name, r, p in rows:
        if w != world:
            world = w
            L.append(r'\world{%s}' % ('Old World' if w == 0 else 'New World'))
            country = None
        if c != country:
            country = c
            L.append(r'\section*{%s}' % tex(c))
        L.append(r'\subsection*{\hypertarget{r%d}{%s} --- \textit{%s}}' % (r['num'], tex(name), tex(p['epithet'])))
        L.append(r'{\small\itshape Identity cluster: %s}\par' % tex(p['identity']))
        for para in p['paragraphs']:
            L.append('')
            L.append(tex(para))
        L.append('')
    L.append(r'\end{document}')
    open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('wrote', os.path.basename(OUT), '-', n, 'regions,', countries, 'countries')


if __name__ == '__main__':
    main()
