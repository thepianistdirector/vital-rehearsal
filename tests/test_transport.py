import json
from pathlib import Path
import subprocess
import sys
import unittest

from _support import ROOT, temporary_directory
from vital_rehearsal import atlas, transport


def request(seq, method, **params):
    return {'id': seq, 'jsonrpc': '2.0', 'method': method, 'params': params}


class TransportTests(unittest.TestCase):
    def test_stdio_handshake_roundtrip_and_no_write_tools(self):
        args = {'prompt': 'compare the formula'}
        messages = [
            request(0, 'tools/list'),
            request(1, 'initialize', protocolVersion='2025-06-18', capabilities={},
                    clientInfo={'name': 'offline-test', 'version': '1'}),
            {'jsonrpc': '2.0', 'method': 'notifications/initialized'},
            request(2, 'tools/list'),
            request(3, 'tools/call', name='assistant.suggest', arguments=args),
            request(4, 'tools/call', name='export', arguments={'output': 'unexpected'}),
            request(5, 'tools/call', name='comparisons.inspect', arguments={'unit': 'mmHg'}),
            request(6, 'ping'),
        ]
        with temporary_directory() as scratch:
            stream = ''.join(json.dumps(m) + '\n' for m in messages)
            result = subprocess.run([sys.executable, '-I', ROOT / 'vital-rehearsal', 'atlas', 'mcp'],
                                    input=stream, text=True, cwd=scratch, capture_output=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(list(Path(scratch).iterdir()), [])
        replies = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual([r['id'] for r in replies], list(range(7)))
        self.assertIn('error', replies[0])
        self.assertEqual(replies[1]['result']['protocolVersion'], '2025-06-18')
        tools = replies[2]['result']['tools']
        self.assertEqual({t['name'] for t in tools}, set(atlas.OPERATIONS))
        for tool in tools:
            self.assertTrue(tool['annotations']['readOnlyHint'])
            self.assertFalse(tool['inputSchema']['additionalProperties'])
        self.assertEqual(json.loads(replies[3]['result']['content'][0]['text']),
                         atlas.call('assistant.suggest', args))
        self.assertIn('error', replies[4])
        self.assertTrue(replies[5]['result']['isError'])
        self.assertEqual(replies[6]['result'], {})

    def test_json_api_rejects_unknown_keys_duplicate_keys_and_paths(self):
        for raw in (b'{"operation":"review","arguments":{}}',
                    b'{"operation":"model.scope","arguments":{},"arguments":{}}',
                    b'{"operation":"model.scope","arguments":{"path":"SENTINEL"}}'):
            response = json.loads(transport.respond(raw))
            self.assertIn('error', response)
            self.assertNotIn('SENTINEL', str(response))
        raw = b'{"operation":"capacity.compare","arguments":{}}'
        self.assertEqual(json.loads(transport.respond(raw))['result'], atlas.call('capacity.compare', {}))
