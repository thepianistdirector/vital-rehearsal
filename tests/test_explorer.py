import json
from pathlib import Path
import subprocess
import sys
import unittest

from _support import ROOT, temporary_directory
from vital_rehearsal.atlas import call


class ExplorerTests(unittest.TestCase):
    def generate(self, path):
        return subprocess.run([sys.executable, '-I', str(ROOT / 'vital-rehearsal'),
                               'atlas', 'explore', '--output', str(path)],
                              capture_output=True, text=True, cwd=ROOT)

    def test_single_file_uses_original_rows_and_review_bases(self):
        with temporary_directory() as directory:
            path = Path(directory) / 'atlas.html'
            result = self.generate(path)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertEqual(list(path.parent.iterdir()), [path])
            html = path.read_text(encoding='utf-8')
            data = json.loads(html.split('<script type="application/json" id="data">')[1]
                              .split('</script>')[0])
            self.assertEqual(data['math'], call('comparisons.inspect', {}))
            self.assertEqual(data['grid'], call('comparisons.challenge', {}))
            self.assertEqual(data['capacity'], call('capacity.compare', {}))
            for case, index in [('derivative', 0), ('derivative', 75), ('capacity', 1)]:
                packet = call('packet.prepare', dict(case=case, select=[index]))['packet']
                proposal = data['proposals'][case][index]
                self.assertIn('approval', call('packet.preview', dict(packet=packet,
                                                                    proposal=proposal)))
            for required in ('CC BY 3.0', 'Catherine Lloyd', 'mmHg/s', 'type="range"',
                             "default-src 'none'", 'Qualified review', 'Fictional capacity'):
                self.assertIn(required, html)
            for remote in ('<script src=', 'fetch(', 'XMLHttpRequest', '<iframe'):
                self.assertNotIn(remote, html)

    def test_preserves_existing_output(self):
        with temporary_directory() as directory:
            path = Path(directory) / 'atlas.html'
            path.write_text('keep')
            result = self.generate(path)
            self.assertEqual(result.returncode, 2)
            self.assertIn('REJECTED', result.stdout)
            self.assertEqual(path.read_text(), 'keep')

    def test_download_quantity_is_available_in_the_unit_picker(self):
        with temporary_directory() as directory:
            path = Path(directory) / 'report.html'
            self.assertEqual(self.generate(path).returncode, 0)
            html = path.read_text()
            data = json.loads(html.split('<script type="application/json" id="data">')[1]
                              .split('</script>')[0])
            self.assertEqual(data['proposals']['capacity'][1]['unit'], 'jobs')
            self.assertIn('<option>jobs</option>', html)
