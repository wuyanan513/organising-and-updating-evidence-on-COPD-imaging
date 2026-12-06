"""Check the frozen candidate IDs and the links in the released graph projection."""
import csv
from pathlib import Path

def read(name):
    with (Path(__file__).parent/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def main():
    candidates=read('candidate_ids.csv')
    articles=read('graph_articles.csv')
    links=read('finding_links.csv')
    candidate_ids={row['merged_row_0_based'] for row in candidates}
    article_ids={row['article_id'] for row in articles}
    finding_ids={row['finding_id'] for row in links}
    span_ids={row['evidence_span_id'] for row in links}
    counts=[(len(candidates),len(candidate_ids),7706),(len(articles),len(article_ids),6074),
            (len(links),len(finding_ids),5933),(len(links),len(span_ids),5933)]
    if any(n!=unique or n!=expected for n,unique,expected in counts):
        raise ValueError('The number of records or unique identifiers differs from the frozen release.')
    if any(row['article_id'] not in article_ids for row in links):
        raise ValueError('A finding points to an unknown article.')
    print('7,706 retained candidates; 6,074 graph articles; 5,933 findings linked to 5,933 passage IDs; zero missing article links.')

if __name__=='__main__':main()
