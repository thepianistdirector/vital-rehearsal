"""Research contract and actual worker regression checks (same-host software evidence)."""
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from vital_rehearsal.research import example,validate,sha,canonical_json,MODEL,run,inspect
from vital_rehearsal.contracts import ContractError
ROOT=Path(__file__).resolve().parents[1]

def sealed(model=MODEL,**changes):
    obj=example(model);obj.update(changes);obj['seal']=sha(canonical_json(obj));return obj

class Research(unittest.TestCase):
    def setUp(self):
        (ROOT/'.cache').mkdir(exist_ok=True)
        self.temp=tempfile.TemporaryDirectory(dir=ROOT/'.cache');self.root=Path(self.temp.name)
    def tearDown(self):self.temp.cleanup()
    def test_seal_binds_settings(self):
        obj=sealed();obj['rtol']=1e-6
        with self.assertRaises(ContractError):validate(obj)
    def test_model_coupling_and_outside_domain_rejected(self):
        for changes in [{'model':'untrusted.py'},{'resistance_scale':1.2},{'time_unit':'minute'},{'samples':True},{'rtol':float('nan')},{'source_sha256':'0'*64},{'coupling':{'drug':'x'}}]:
            obj=example(MODEL);obj.update(changes)
            with self.assertRaises((ContractError,ValueError)):validate(obj,False)
    def test_scheduler_duplicate_and_boolean_rejected(self):
        for changes in [{'servers':True},{'jobs':[{'id':'x','arrival_s':0,'service_s':1}]*2},{'jobs':[{'id':'x','arrival_s':-1,'service_s':1}]}]:
            with self.assertRaises(ContractError):validate(sealed('synthetic-fcfs',**changes))
    def test_scheduler_known_two_server_schedule(self):
        spec=sealed('synthetic-fcfs',servers=2,jobs=[{'id':'a','arrival_s':0,'service_s':3},{'id':'b','arrival_s':0,'service_s':1},{'id':'c','arrival_s':0,'service_s':2},{'id':'d','arrival_s':4,'service_s':1}])
        directory,result=run(spec,self.root)
        self.assertEqual(result['execution_state'],'COMPLETED')
        rows=list(csv.DictReader((directory/'schedule.csv').read_text().splitlines()))
        self.assertEqual([(r['id'],float(r['start_s']),float(r['finish_s'])) for r in rows],[('a',0,3),('b',0,1),('c',1,3),('d',4,5)])
        self.assertEqual(inspect(directory)['metrics']['mean_wait_s'],.25)
    def test_actual_numerical_source_run_retains_semantic_warning(self):
        directory,result=run(sealed(duration_s=.1,samples=6),self.root)
        self.assertEqual(result['execution_state'],'COMPLETED')
        self.assertGreater(result['diagnostics']['source_derivative_max_abs_error_mmHg_per_s'],6)
        self.assertEqual(len(list(csv.DictReader((directory/'trajectory.csv').read_text().splitlines()))),6)
        self.assertEqual(inspect(directory)['conclusion'],'NUMERICAL_OUTPUT_WITH_SOURCE_WARNINGS')
        self.assertIn('NOT_ESTABLISHED',result['diagnostics']['physiological_validity'])
    def test_timeout_kept_and_new_attempt_preserves_previous(self):
        first,result=run(sealed(timeout_s=.01),self.root)
        self.assertEqual(result['execution_state'],'TIMED_OUT')
        firstbytes=(first/'manifest.json').read_bytes()
        second,result=run(sealed('synthetic-fcfs'),self.root)
        self.assertNotEqual(first,second);self.assertEqual(firstbytes,(first/'manifest.json').read_bytes())
        self.assertEqual(inspect(first)['execution_state'],'TIMED_OUT')
    def test_manifest_rejects_modified_or_added_artifacts(self):
        directory,result=run(sealed('synthetic-fcfs'),self.root)
        (directory/'schedule.csv').write_text('changed')
        with self.assertRaises(ContractError):inspect(directory)
    def test_original_archive_reruns_after_source_package_is_not_on_path(self):
        directory,result=run(sealed('synthetic-fcfs'),self.root)
        p=subprocess.run([sys.executable,'-I',str(directory/'source.pyz'),'research','run',str(directory/'study.json'),'--output',str(self.root/'rerun')],capture_output=True,text=True,cwd=self.root)
        self.assertEqual(p.returncode,0,p.stdout+p.stderr)
        other=Path(json.loads(p.stdout)['bundle'])
        self.assertEqual((directory/'schedule.csv').read_bytes(),(other/'schedule.csv').read_bytes())


    def test_timeline_bar_matches_schedule_and_equation(self):
        directory, _ = run(sealed('synthetic-fcfs'), self.root)
        report = (directory / 'report.html').read_text()
        import xml.etree.ElementTree as ET
        chart = ET.fromstring('<svg' + report.split('<svg', 1)[1].split('</svg>')[0] + '</svg>')
        self.assertTrue(chart.findtext('title'))
        self.assertTrue(chart.findtext('desc'))
        bars = chart.findall('.//rect')
        self.assertEqual(len(bars), 12)
        self.assertAlmostEqual(float(bars[1].get('x')) - float(bars[0].get('x')),
                               float(bars[0].get('width')))
        self.assertIn('job-0001', bars[1].findtext('title'))
        self.assertIn('1.5', bars[1].findtext('title'))
        self.assertIn('0.5', bars[1].findtext('title'))
        self.assertIn('max(', report)
        self.assertIn('schedule.csv', report)
        self.assertIn('<caption>Service intervals in seconds</caption>', report)
        self.assertNotRegex(report, r'https?://|<script')
        self.assertEqual(inspect(directory)['metrics']['mean_wait_s'], 2.75)

    def test_compact_queue_is_refused_before_creating_a_timeline_attempt(self):
        from vital_rehearsal.contracts import MAX_JSON_BYTES
        jobs = [dict(id=f'{i:040d}', arrival_s=0, service_s=1) for i in range(10000)]
        spec = sealed('synthetic-fcfs', jobs=jobs)
        self.assertLess(len(json.dumps(spec, separators=(',', ':'))), MAX_JSON_BYTES)
        self.assertGreater(len(canonical_json(spec)), MAX_JSON_BYTES)
        output = self.root / 'attempts'
        with self.assertRaisesRegex(ContractError, '1 MiB'):
            run(spec, output)
        self.assertFalse(output.exists())

    def test_schedule_reader_rejects_a_plausible_but_wrong_finish(self):
        from vital_rehearsal.research import schedule_rows
        spec = sealed('synthetic-fcfs')
        directory, _ = run(spec, self.root)
        path = directory / 'schedule.csv'
        with path.open(newline='') as stream:
            records = list(csv.DictReader(stream))
        self.assertEqual(float(records[1]['finish_s']), 3.0)
        records[1]['finish_s'] = '4.0'
        with path.open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
        with self.assertRaisesRegex(ContractError, 'job-0001'):
            schedule_rows(directory, spec)

    def test_timeline_two_servers_cap_and_escaping(self):
        from vital_rehearsal.research import schedule_rows, timeline
        jobs = [{'id': f'j{i:03}', 'arrival_s': 0, 'service_s': 1} for i in range(201)]
        spec = sealed('synthetic-fcfs', servers=2, jobs=jobs, service_delay_s=0.5)
        directory, _ = run(spec, self.root)
        report = (directory / 'report.html').read_text()
        self.assertEqual(report.count('<rect '), 200)
        self.assertIn('1 omitted', report)
        self.assertIn('Server 0', report)
        self.assertIn('Server 1', report)
        self.assertIn('j200</th>', report)
        # Exercise the presentation layer with hostile text without accepting it as input.
        csv_path = directory / 'schedule.csv'
        csv_path.write_text(csv_path.read_text().replace('j000', '<script>&'))
        with self.assertRaises(ContractError):
            schedule_rows(directory, spec)
        with csv_path.open(newline='') as stream:
            view = timeline(directory, spec, rows=list(csv.DictReader(stream)))
        self.assertNotIn('<script>', view)
        self.assertIn('&lt;script&gt;&amp;', view)
        with self.assertRaises(ContractError):
            inspect(directory)

    def test_incomplete_attempt_has_no_timeline(self):
        from unittest.mock import patch
        with patch('subprocess.Popen', side_effect=OSError('unavailable')):
            directory, _ = run(sealed('synthetic-fcfs'), self.root)
        self.assertNotIn('<svg', (directory / 'report.html').read_text())
        self.assertEqual(inspect(directory)['execution_state'], 'FAILED')


    def test_worker_completion_requires_a_renderable_schedule(self):
        from unittest.mock import patch
        from vital_rehearsal.scheduler import solve

        def launch(args, **kwargs):
            directory = Path(args[-1])
            completed = solve(spec, directory)
            csv_file = directory / 'schedule.csv'
            rows = csv_file.read_text().splitlines()
            if fault == 'missing':
                csv_file.unlink()
            elif fault == 'empty':
                csv_file.write_text('')
            elif fault == 'column':
                csv_file.write_text(csv_file.read_text().replace('start_s', 'unknown'))
            elif fault == 'truncated':
                csv_file.write_text(chr(10).join(rows[:-1]))
            elif fault == 'nonfinite':
                csv_file.write_text(csv_file.read_text().replace('1.5', 'nan'))
            elif fault in ('finish', 'arrival', 'overlap', 'order', 'server'):
                with csv_file.open(newline='') as stream:
                    records = list(csv.DictReader(stream))
                self.assertEqual(records[1]['id'], 'job-0001')
                if fault == 'finish':
                    records[1]['finish_s'] = '4.0'
                elif fault == 'arrival':
                    records[1].update(arrival_s='0.5', wait_s='1.0')
                elif fault == 'overlap':
                    records[1].update(start_s='1.0', finish_s='2.5', wait_s='0.0')
                elif fault == 'order':
                    records[0], records[1] = records[1], records[0]
                else:
                    records[1]['server'] = '0'
                with csv_file.open('w', newline='') as stream:
                    writer = csv.DictWriter(stream, fieldnames=list(records[0]))
                    writer.writeheader()
                    writer.writerows(records)
            elif fault == 'missing metric':
                del completed['metrics']['mean_wait_s']
            elif fault in ('mean_wait_s', 'max_wait_s', 'makespan_s'):
                completed['metrics'][fault] = 0
            elif fault == 'float count':
                completed['metrics']['jobs'] = float(len(spec['jobs']))
            elif fault == 'boolean count':
                completed['metrics']['jobs'] = True
            elif fault == 'boolean wait':
                completed['metrics']['mean_wait_s'] = False
            elif fault == 'reply':
                completed = []
            (directory / 'worker-result.json').write_text(json.dumps(completed))
            return Worker()

        class Worker:
            def wait(self, timeout):
                return 0

        for fault in ('missing', 'empty', 'column', 'truncated', 'nonfinite', 'reply',
                      'finish', 'arrival', 'overlap', 'order', 'server',
                      'mean_wait_s', 'max_wait_s', 'makespan_s', 'missing metric',
                      'float count', 'boolean count', 'boolean wait'):
            if fault in ('boolean count', 'boolean wait'):
                spec = sealed('synthetic-fcfs', jobs=example('synthetic-fcfs')['jobs'][:1])
            else:
                spec = sealed('synthetic-fcfs', servers=2 if fault == 'server' else 1)
            with self.subTest(fault=fault), patch('subprocess.Popen', side_effect=launch):
                directory, result = run(spec, self.root)
                self.assertEqual(result['execution_state'], 'FAILED')
                self.assertEqual(result['conclusion'], 'NO_SCIENTIFIC_RESULT')
                self.assertIn('error', result)
                self.assertEqual(inspect(directory), result)
                self.assertTrue((directory / 'worker-result.json').exists())
                self.assertNotIn('metrics', result)
                if fault == 'mean_wait_s':
                    reply = json.loads((directory / 'worker-result.json').read_text())
                    self.assertEqual(reply['metrics']['mean_wait_s'], 0)
                    self.assertIn(fault, result['error'])
                self.assertNotIn('<svg', (directory / 'report.html').read_text())

if __name__=='__main__':unittest.main()
