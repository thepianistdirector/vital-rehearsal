"""Optional offline Chromium check. Run with Playwright and a local Chromium binary."""
import json
from pathlib import Path
import shutil
import subprocess
import unittest

from playwright.sync_api import sync_playwright

from _support import ROOT, temporary_directory


class OfflineReader(unittest.TestCase):
    def test_review_the_downloaded_selection(self):
        with temporary_directory() as tmp, sync_playwright() as playwright:
            root = Path(tmp)

            def cli(*args):
                result = subprocess.run([ROOT / '.venv/bin/python', '-I', ROOT / 'vital-rehearsal',
                                         'atlas', *args], cwd=root, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                return json.loads(result.stdout)

            cli('explore', '--output', 'lesson.html')
            browser = playwright.chromium.launch(executable_path=shutil.which('chromium'))
            page = browser.new_page(offline=True, accept_downloads=True)
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.on('request', lambda r: errors.append(r.resource_type))
            page.set_content((root / 'lesson.html').read_text())
            page.focus('#position')
            page.keyboard.press('ArrowRight')
            self.assertIn('0.05 s', page.inner_text('#time'))
            page.click('#peak')

            def preview(case, index, wrong, unit):
                self.assertIn(f'--select {index}', page.inner_text('#commands'))
                self.assertEqual(page.input_value('#unit'), unit)
                page.select_option('#unit', wrong)
                self.assertIn('Wrong unit', page.inner_text('#feedback'))
                self.assertFalse(page.is_visible('#save'))
                self.assertIsNone(page.get_attribute('#save', 'href'))
                page.select_option('#unit', unit)
                with page.expect_download(timeout=5000) as download:
                    page.click('#save')
                proposal = root / f'{case}.json'
                download.value.save_as(proposal)
                self.assertEqual(json.loads(proposal.read_text())['unit'], unit)
                package = cli('export', '--case', case, '--select', str(index), '--output', case)
                review = cli('review', '--packet', f'{case}/packet.json', '--proposal', proposal)
                self.assertEqual(review['base'], package['revision'])

            preview('derivative', 75, 'mmHg', 'mmHg/s')
            page.click('#queueTab')
            page.click('#late')
            self.assertIn('Longer hours', page.inner_text('#preferred'))
            preview('capacity', 1, 'h', 'jobs')
            page.click('#mathTab')
            self.assertIn('3.75 s', page.inner_text('#time'))
            self.assertEqual(errors, [])
            browser.close()


if __name__ == '__main__':
    unittest.main()
