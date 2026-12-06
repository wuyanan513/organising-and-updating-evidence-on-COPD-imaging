"""Run the archived graph builder in an isolated tree with one constructed finding."""
import argparse
import csv
from pathlib import Path
import shutil
import subprocess
import sys

def table(file,fields,record):
    with file.open('w',encoding='utf-8',newline='') as stream:
        w=csv.writer(stream);w.writerow(fields);w.writerow(record)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True,help='New, writable output directory')
    target=parser.parse_args().out.resolve()
    target.mkdir(parents=True,exist_ok=False)
    scripts=target/'src'
    shutil.copytree(Path(__file__).resolve().parent/'src',scripts)
    nodes=target/'graph/nodes';nodes.mkdir(parents=True)
    (target/'graph/releases').mkdir()
    table(nodes/'articles.csv',['article_id','title','publication_year'],['ARTICLE_DEMO','Synthetic example article',2000])
    table(nodes/'findings_machine_abstract.csv',
          ['finding_id','article_id','evidence_span_id','source_text','source_sentence_index','imaging_domains','biomarkers','outcomes','direction','human_verified'],
          ['FIND_DEMO','ARTICLE_DEMO','SPAN_DEMO','A constructed sentence links measurement A to outcome B.',1,'Example domain','Measurement A','Outcome B','unspecified',False])
    subprocess.run([sys.executable,'-B',str(scripts/'build_rdf_release.py')],cwd=target,check=True)
    rdf=(target/'graph/releases/machine_preview.ttl').read_text(encoding='utf-8')
    for element in ('copdkg:supportedBy','copdkg:reports','SPAN_DEMO','A constructed sentence'):
        if element not in rdf:raise ValueError(f'Missing {element}')
    print('Verified the article–finding–passage links in the constructed example.')

if __name__=='__main__':main()
