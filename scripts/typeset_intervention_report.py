"""Render the study Markdown as a printable PDF with Pandoc and Typst."""
import argparse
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
    args=parser.parse_args()
    d=Path(__file__).resolve().parents[1]/'results/intervention-symmetry'
    body=subprocess.check_output([args.pandoc,'-f','gfm','-t','typst',str(d/'REPORT.md')],text=True)
    body=body.replace('image("localization-and-horizon.png")','image("localization-and-horizon.png",width:100%)')
    with NamedTemporaryFile('w',dir=d,suffix='.typ') as src:
        src.write(HEADER+body);src.flush()
        data,warnings=typst.compile_with_warnings(src.name)
        if warnings:
            raise RuntimeError([str(w) for w in warnings])
    (d/'intervention-study.pdf').write_bytes(data)

if __name__=='__main__':
    main()
