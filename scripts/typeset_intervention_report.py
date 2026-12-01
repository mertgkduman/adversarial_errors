"""Render the study Markdown as a printable PDF with Pandoc and Typst."""
import argparse
from datetime import date
import json
from pathlib import Path
import subprocess
from tempfile import NamedTemporaryFile

import typst

HEADER = """
#set document(title: "How BP interventions resolve physical ambiguity", date: datetime(year: 2026, month: 11, day: 29))
#set page(paper:"a4", margin:(x:17mm,y:16.5mm), numbering:"1")
#set text(font:"Libertinus Serif", size:10.6pt, lang:"en")
#set par(leading:0.62em,spacing:.8em)
#show heading: set text(fill:rgb("#155d55"))
#show heading.where(level:1): set text(size:23pt)
#set table(stroke:none,inset:4pt)
#show table: set text(size:9pt)
#show link: set text(fill:rgb("#155d55"))
#show figure.where(kind:table): set block(breakable:false)
#show figure.caption: set text(size:9pt)
#let horizontalrule = line(length:100%)
"""

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--pandoc',default='pandoc')
    parser.add_argument('--directory',type=Path)
    parser.add_argument('--title',default='How BP interventions resolve physical ambiguity')
    parser.add_argument('--date', type=date.fromisoformat, default=date(2026, 11, 29))
    parser.add_argument('--filename',default='intervention-study.pdf')
    parser.add_argument('--page-before',action='append',default=[],metavar='SECTION')
    args=parser.parse_args()
    d=args.directory or Path(__file__).resolve().parents[1]/'results/intervention-symmetry'
    reader='gfm+tex_math_dollars' if args.directory else 'gfm'
    body=subprocess.check_output([args.pandoc,'-f',reader,'-t','typst',str(d/'REPORT.md')],text=True)
    body=body.replace('image("localization-and-horizon.png")','image("localization-and-horizon.png",width:100%)')
    body=body.replace('image("cutoff-evidence.png")','image("cutoff-evidence.png",width:100%)')
    for section in args.page_before:
        token='\n== '+section+'\n'
        if token not in body:
            raise ValueError(f'missing section {section}')
        body=body.replace(token,'\n#pagebreak()\n'+token)
    header=HEADER.replace('"How BP interventions resolve physical ambiguity"',json.dumps(args.title))
    header=header.replace("year: 2026, month: 11, day: 29",
                          f"year: {args.date.year}, month: {args.date.month}, day: {args.date.day}")
    with NamedTemporaryFile('w',dir=d,suffix='.typ') as src:
        src.write(header+body);src.flush()
        data,warnings=typst.compile_with_warnings(src.name)
        if warnings:
            raise RuntimeError([str(w) for w in warnings])
    (d/args.filename).write_bytes(data)

if __name__=='__main__':
    main()
