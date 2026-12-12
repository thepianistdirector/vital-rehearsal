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

    def test_negotiation_requires_client_identity_version_and_capabilities(self):
        good = dict(protocolVersion='2025-06-18', capabilities={},
                    clientInfo=dict(name='reader', version='1'))
        for invalid in ({}, dict(good, capabilities=[]), dict(good, protocolVersion=1),
                        dict(good, clientInfo={}), dict(good, clientInfo=dict(name='', version='1'))):
            with self.subTest(params=invalid):
                session = transport.Session()
                reply = session.reply(json.dumps(request(1, 'initialize', **invalid)).encode())
                self.assertEqual(reply['error']['code'], -32602)
                self.assertEqual(session.phase, 'new')
                self.assertIn('result', session.reply(json.dumps(request(2, 'initialize', **good)).encode()))

    def test_oversized_line_is_drained_before_the_next_request(self):
        ping = json.dumps(request(1, 'ping')).encode()
        exact = ping.ljust(transport.MAX_JSON_BYTES - 1)
        sep = bytes([10])
        proc = subprocess.run([sys.executable, '-I', ROOT / 'vital-rehearsal', 'atlas', 'mcp'],
                              input=sep.join([exact, exact+b' ', exact*3, ping])+sep,
                              capture_output=True, check=True, timeout=10)
        replies = [json.loads(line) for line in proc.stdout.splitlines()]
        self.assertEqual(['result' in r for r in replies], [True, False, False, True])

    def test_json_null_array_arguments_are_rejected(self):
        for operation, fields in [('assistant.suggest', dict(prompt='grid', select=None)),
                                  ('capacity.compare', dict(arrival_hours=None)),
                                  ('packet.prepare', dict(select=None))]:
            request_bytes = json.dumps(dict(operation=operation, arguments=fields)).encode()
            self.assertIn('error', json.loads(transport.respond(request_bytes)))

    def test_malformed_initialized_notification_cannot_enable_tools(self):
        init = request(1, 'initialize', protocolVersion='2025-06-18', capabilities={},
                       clientInfo={'name': 'reader', 'version': '1'})
        notice = {'jsonrpc': '2.0', 'method': 'notifications/initialized'}
        for invalid in (None, [], 1, False, 'ready'):
            with self.subTest(params=invalid):
                session = transport.Session()

                def send(message):
                    return session.reply(json.dumps(message).encode())

                self.assertIn('result', send(init))
                self.assertIsNone(send(dict(notice, params=invalid)))
                self.assertEqual(session.phase, 'negotiated')
                self.assertEqual(send(request(2, 'tools/list'))['error']['code'], -32002)
                self.assertEqual(send(request(3, 'ping'))['result'], {})
                self.assertIsNone(send(dict(notice, params={})))
                self.assertIn('tools', send(request(4, 'tools/list'))['result'])
