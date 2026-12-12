import argparse
import io
from contextlib import redirect_stdout
import unittest

from _support import ROOT
from vital_rehearsal import research


class HelpTests(unittest.TestCase):
    def test_each_public_command_ends_with_a_parseable_example(self):
        parser = research.build_parser()
        self.assertNotIn("_worker", parser.format_help())
        actions, = [a for a in parser._actions if isinstance(a, argparse._SubParsersAction)]
        for name in actions.choices:
            if name == "_worker":
                continue
            with self.subTest(name=name), redirect_stdout(io.StringIO()) as out:
                with self.assertRaises(SystemExit) as exit_status:
                    parser.parse_args([name, "--help"])
                self.assertEqual(exit_status.exception.code, 0)
                line = out.getvalue().strip().splitlines()[-1]
                prefix = "Example: .venv/bin/python -I vital-rehearsal research "
                self.assertTrue(line.startswith(prefix + name), line)
                self.assertEqual(parser.parse_args(line.removeprefix(prefix).split()).command, name)
