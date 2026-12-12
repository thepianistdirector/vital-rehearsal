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
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=shutil.which('chromium'))
            try:
                for width in (375, 1280):
                    with self.subTest(width=width), temporary_directory() as tmp:
                        page = browser.new_page(offline=True, accept_downloads=True,
                                                viewport={'width': width, 'height': 900})
                        try:
                            self.check_reader(page, Path(tmp), width)
                        finally:
                            page.close()
            finally:
                browser.close()

    def check_reader(self, page, root, width):
        def cli(*args, status=0):
            result = subprocess.run([ROOT / '.venv/bin/python', '-I', ROOT / 'vital-rehearsal',
                                     'atlas', *args], cwd=root, text=True, capture_output=True,
                                    timeout=15)
            self.assertEqual(result.returncode, status, result.stdout + result.stderr)
            return json.loads(result.stdout)

        def download(name):
            with page.expect_download(timeout=5000) as event:
                page.click('#save')
            path = root / name
            event.value.save_as(path)
            return path

        def preview(case, index, wrong, unit, previous):
            self.assertLessEqual(page.evaluate('document.documentElement.scrollWidth'), width)
            self.assertIn(f'--select {index}', page.inner_text('#commands'))
            self.assertEqual(page.input_value('#unit'), unit)
            page.select_option('#unit', wrong)
            self.assertIn('Wrong unit', page.inner_text('#feedback'))
            self.assertFalse(page.is_visible('#save'))
            self.assertIsNone(page.get_attribute('#save', 'href'))
            page.select_option('#unit', unit)
            self.assertTrue(page.is_visible('#save'))
            proposal = download(f'{case}.json')
            self.assertEqual(json.loads(proposal.read_text())['unit'], unit)
            package = cli('export', '--case', case, '--select', str(index), '--output', case)
            packet = f'{case}/packet.json'
            stale = cli('review', '--packet', packet, '--proposal', previous, status=2)
            self.assertIn('Stale', stale['reason'])
            review = cli('review', '--packet', packet, '--proposal', proposal)
            self.assertEqual(review['base'], package['revision'])

        cli('explore', '--output', 'lesson.html')
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('request', lambda r: errors.append(r.resource_type))
        page.set_default_timeout(5000)
        page.set_content((root / 'lesson.html').read_text(encoding='utf-8'))
        initial = download('zero.json')
        page.focus('#position')
        page.keyboard.press('ArrowRight')
        self.assertIn('0.05 s', page.inner_text('#time'))
        page.click('#peak')
        preview('derivative', 75, 'mmHg', 'mmHg/s', initial)
        page.click('#queueTab')
        self.assertIn('Extra site', page.inner_text('#preferred'))
        early = download('opening.json')
        page.click('#late')
        self.assertIn('Longer hours', page.inner_text('#preferred'))
        preview('capacity', 1, 'h', 'jobs', early)
        page.click('#mathTab')
        self.assertIn('3.75 s', page.inner_text('#time'))
        self.assertEqual(errors, [])


if __name__ == '__main__':
    unittest.main()
