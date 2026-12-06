"""Verify published snapshot summaries and exercise the study's artifact guard."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
from artifact_guard import stamp, verify
from transactional_replay import run_in_staging


def guard_checks(root):
    source, artifact, manifest = (root/x for x in ['input.txt','derived.txt','guard.json'])
    source.write_text('example version 1', encoding='utf-8')
    artifact.write_text('example result', encoding='utf-8')
    inputs, outputs, parameters = {'example':source}, {'result':artifact}, {'mode':'example'}
    stamp(manifest, inputs, parameters, outputs)
    assert verify(manifest, inputs, parameters, outputs)
    for target, text, message in [(source,'example version 2','STALE INPUTS'),
                                   (artifact,'changed output','OUTPUT MISMATCH')]:
        previous = target.read_bytes()
        target.write_text(text, encoding='utf-8')
        try:
            verify(manifest, inputs, parameters, outputs)
        except ValueError as exc:
            if not str(exc).startswith(message): raise
        else:
            raise RuntimeError('Incorrectly accepted modified bytes')
        target.write_bytes(previous)


def transaction_checks(root):
    source = root/'example_project'
    releases = root/'example_releases'
    source.mkdir()
    (source/'record').write_text('initial',encoding='utf-8')
    def accept(staged):
        (staged/'record').write_text('verified change',encoding='utf-8')
        return {'verified': True}
    committed = run_in_staging(source,releases,accept)
    journal = releases/'CURRENT.json'
    previous = journal.read_bytes()
    def fail(staged):
        raise RuntimeError('intentional validation failure')
    try:
        run_in_staging(source,releases,fail)
    except RuntimeError as error:
        if str(error) != 'intentional validation failure': raise
    else:
        raise RuntimeError('Expected staging failure')
    assert journal.read_bytes() == previous
    assert (releases/committed['project']/'record').read_text(encoding='utf-8') == 'verified change'
    assert (source/'record').read_text(encoding='utf-8') == 'initial'
    assert len(list(releases.glob('*/FAILED.json'))) == 1


def check(data):
    by_name = {r['case']:r for r in data['snapshots']}
    baseline = by_name['baseline']
    expected = {'new':(3,3,60), 'modified':(2,2,45), 'excluded':(1,1,24),
                'unchanged':(2,2,45), 'no_incoming':(2,2,45)}
    assert len(by_name)==7 and len(expected)==5
    for name, counts in expected.items():
        case=by_name[name]
        assert (case['articles'], case['findings'], case['rdf_triples']) == counts
        assert case['vector_rows']==case['community_rows']==case['findings']
    for name in ['unchanged','no_incoming']:
        assert by_name[name]['embedding_digest']==baseline['embedding_digest']
    assert by_name['modified']['embedding_digest']!=baseline['embedding_digest']
    frozen=by_name['current_snapshot']
    assert (frozen['articles'],frozen['findings'],frozen['rdf_triples'])==(6074,5933,89236)
    assert frozen['vector_rows']==frozen['community_rows']==10
    assert all(row['embedding_rows']==row['findings'] and row['embedding_columns']==768 for row in by_name.values())
    assert len(data['failure_injections'])==2
    assert all(r['failed_release_not_published'] and r['previous_pointer_and_source_unchanged'] for r in data['failure_injections'])
    assert len(data['answer_cache_checks'])==11 and all(data['answer_cache_checks'].values())
    assert not data['automatic_retraction'] and not data['answer_model_called']
    return {'constructed_update_scenarios':5,'fault_injections':2,'frozen_snapshot_findings':5933,
            'answer_cache_checks':11,'local_guard_checks':['unchanged','source_edit','output_edit']}


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--work-dir',type=Path,help='New directory in which to retain the synthetic check files')
    option=parser.parse_args()
    data=json.loads(Path(__file__).with_name('snapshot_summary.json').read_text(encoding='utf-8'))
    result=check(data)
    if option.work_dir is None:
        with TemporaryDirectory() as name:
            guard_checks(Path(name))
            transaction_checks(Path(name))
    else:
        option.work_dir.mkdir(parents=True,exist_ok=False)
        guard_checks(option.work_dir)
        transaction_checks(option.work_dir)
    result['local_transaction_checks']=['commit', 'failed_validation_keeps_previous_release']
    print(json.dumps(result,indent=2))

