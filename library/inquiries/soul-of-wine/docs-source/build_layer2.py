#!/usr/bin/env python3
"""Write layer2-descriptions.tex, the source of ../docs/layer2-descriptions.pdf.

Run from this folder:  python3 build_layer2.py
Then:                  pdflatex layer2-descriptions.tex   (twice)
and move the PDF to ../docs/.

The profiles are read from the region data the site already carries
(chronicle/codex-vini/region_profiles.json), with the two regions that file
lacks taken from layer2_supplement.json. The one-word identities and the
order come from ../data/identity_pca.json, which also governs the identity
cluster where the carried profile disagrees. CORRECTIONS restores letters the
carried data lost; each is listed so that it can be checked.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
PROFILES = os.path.join(ROOT, 'chronicle', 'codex-vini', 'region_profiles.json')
IDENTITY = os.path.join(HERE, '..', 'data', 'identity_pca.json')
SUPPLEMENT = os.path.join(HERE, 'layer2_supplement.json')
OUT = os.path.join(HERE, 'layer2-descriptions.tex')

FIELDS = ['Climate', 'Soils', 'Principal Varieties', 'Winemaking',
          'Production Structure', 'Historical Position']

# (region, text as carried, text as it should read)
CORRECTIONS = [
    ('Dalmatian Coast', 'Dobri■i■', 'Dobričić'),
    ('Dalmatian Coast', 'Dinga■', 'Dingač'),
    ('Dalmatian Coast', 'Kor■ula', 'Korčula'),
    ('Beaujolais', 'CO■', 'CO₂'),
    ('Tokaj', 'Hárslevel■', 'Hárslevelű'),
    ('Tokaj', 'Disznók■', 'Disznókő'),
    ('Goriška Brda', 'Sim■i■', 'Simčič'),
    ('Santorini', 'pumice,ite, and ash', 'pumice, perlite, and ash'),
    ('Tuscany', 'clay-maite', 'clay-marlite'),
]

RIGHTS = (r'\copyright\ Jure Skarabot \quad\textperiodcentered\quad MMXXVI'
          r' \quad\textperiodcentered\quad All rights reserved')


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
    profiles = json.load(open(PROFILES, encoding='utf-8'))
    profiles += json.load(open(SUPPLEMENT, encoding='utf-8'))
    by_name = {p['name']: p for p in profiles}
    identity = json.load(open(IDENTITY, encoding='utf-8'))

    for region, old, new in CORRECTIONS:
        p, hits = by_name[region], 0
        for k in FIELDS:
            hits += p[k].count(old)
            p[k] = p[k].replace(old, new)
        if hits == 0:
            sys.exit('a correction no longer applies: %s / %s' % (region, old))
    left = [p['name'] for p in profiles if any('■' in p[k] for k in FIELDS)]
    if left:
        sys.exit('letters still missing in: %s' % ', '.join(left))

    rows = []
    for r in identity:
        p = by_name.get(r['name'])
        if p is None:
            sys.exit('no profile for %s' % r['name'])
        if p['epithet'] != r['metaphor']:
            sys.exit('the word disagrees for %s' % r['name'])
        if p['identity'] != r['cluster']:
            # The analysis output governs; the carried profile is behind it.
            print('cluster taken from the analysis for %s: %s (profile says %s)'
                  % (r['name'], r['cluster'], p['identity']))
            p['identity'] = r['cluster']
        rows.append((0 if r['world'] == 'Old' else 1, r['country'], r['name'], r, p))
    rows.sort(key=lambda x: x[:3])
    n, countries = len(rows), len({x[1] for x in rows})

    L = []
    L.append(r'''\documentclass[11pt]{article}
\usepackage{vinotheca}
\usepackage{textcomp}
\usepackage{multicol}
\usepackage{fancyhdr}
\hypersetup{pdftitle={The Soul of Wine --- Region Profiles: Terroir},pdfauthor={Jure Skarabot}}
\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0pt}
\fancyfoot[C]{\small\thepage}
\fancyfoot[L]{\footnotesize\itshape The Soul of Wine}
\fancyfoot[R]{\footnotesize thevinotheca.com}
\emergencystretch=2em
\titlespacing*{\section}{0pt}{1.4em}{0.4em}
\titlespacing*{\subsection}{0pt}{1.1em}{0.1em}
\newcommand{\world}[1]{\clearpage{\LARGE\bfseries #1}\par\vspace{0.3em}\hrule\vspace{0.6em}}
\newcommand{\glancecountry}[1]{\par\vspace{0.55em}{\small\bfseries #1}\par}
\newcommand{\glance}[3]{{\footnotesize\hyperlink{#1}{#2}\dotfill\textit{#3}}\par}
\begin{document}
''')
    L.append(r'\vinothecaTitle{The Soul of Wine}{Region Profiles --- Terroir}'
             r'{%d regions \textperiodcentered{} %d countries}' % (n, countries))
    L.append(r'''
\vspace{0.3em}\hrule\vspace{1em}

Factual terroir profiles covering climate, soils, principal varieties, winemaking,
production structure, and historical position, organised by Old World and New World,
then by country. Each region carries the one word that names its identity in
\emph{The Soul of Wine}, and the identity cluster it belongs to. The descriptions were
processed by NLP (TF-IDF vectorisation) to produce the terroir classification, fully
independent of the identity analysis.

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
        for k in FIELDS:
            L.append(r'\textbf{%s:} %s\par' % (k, tex(p[k])))
        L.append('')
    L.append(r'''\vfill
\begin{center}
  {\small ''' + RIGHTS + r'''}
\end{center}
\end{document}''')
    open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('wrote', os.path.basename(OUT), '-', n, 'regions,', countries, 'countries')


if __name__ == '__main__':
    main()
