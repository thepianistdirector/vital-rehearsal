"""Local JSON and MCP stdio adapters. No listener, credentials or filesystem tools."""
import inspect
import json
import sys

from .atlas import OPERATIONS, call
from .contracts import ContractError, MAX_JSON_BYTES, decode_json

VERSIONS = ('2025-06-18', '2025-03-26', '2024-11-05')
FIELDS = {
    'intervals': {'type': 'integer', 'minimum': 4, 'maximum': 124},
    'case': {'type': 'string', 'enum': ['derivative', 'capacity']},
    'select': {'type': 'array', 'items': {'type': 'integer', 'minimum': 0},
               'uniqueItems': True, 'minItems': 1, 'maxItems': 20},
    'prompt': {'type': 'string', 'minLength': 1, 'maxLength': 240},
    'samples': {'type': 'integer', 'minimum': 2, 'maximum': 500},
    'duration_s': {'type': 'number', 'minimum': 0.01, 'maximum': 10},
    'unit': {'type': 'string', 'enum': ['mmHg/s']},
    'model': {'type': 'string', 'enum': ['synthetic-fcfs', 'bental-2006-combination']},
    'arrival_hours': {'type': 'array', 'minItems': 1, 'maxItems': 96,
                      'items': {'type': 'integer', 'minimum': 0, 'maximum': 11}},
    'packet': {'type': 'object'},
    'proposal': {'type': 'object'},
}


def tools():
    for name, function in OPERATIONS.items():
        params = inspect.signature(function).parameters
        schema = {'type': 'object', 'properties': {k: FIELDS[k] for k in params},
                  'additionalProperties': False,
                  'required': [k for k, p in params.items() if p.default is inspect.Parameter.empty]}
        yield {'name': name, 'description': inspect.getdoc(function), 'inputSchema': schema,
               'annotations': {'readOnlyHint': True, 'openWorldHint': False}}


def respond(raw):
    """In-process byte API for a single bounded UTF-8 JSON request."""
    try:
        data = decode_json(raw)
        if not isinstance(data, dict) or set(data) != {'operation', 'arguments'}:
            raise ContractError('Expected operation and arguments.')
        result = {'result': call(data['operation'], data['arguments'])}
    except ContractError as exc:
        result = {'error': str(exc)}
    except (ValueError, ImportError):
        result = {'error': 'Invalid input or unavailable numerical dependencies.'}
    return json.dumps(result, allow_nan=False).encode()


def _error(seq, code, message):
    return {'jsonrpc': '2.0', 'id': seq, 'error': {'code': code, 'message': message}}


class Session:
    def __init__(self):
        self.phase = 'new'

    def reply(self, raw):
        try:
            req = decode_json(raw)
        except ContractError:
            return _error(None, -32700, 'Invalid or oversized JSON.')
        if (not isinstance(req, dict) or req.get('jsonrpc') != '2.0'
                or not isinstance(req.get('method'), str)):
            return _error(None, -32600, 'Invalid request.')
        method = req['method']
        if 'id' not in req:
            if method == 'notifications/initialized' and self.phase == 'negotiated':
                self.phase = 'ready'
            return None
        seq, params = req['id'], req.get('params', {})
        if type(seq) not in (int, str):
            return _error(None, -32600, 'Invalid request ID.')
        if not isinstance(params, dict):
            return _error(seq, -32602, 'Expected object parameters.')
        if method == 'initialize' and self.phase == 'new':
            requested = params.get('protocolVersion')
            client = params.get('clientInfo')
            if (not isinstance(requested, str) or not requested.strip()
                    or not isinstance(params.get('capabilities'), dict)
                    or not isinstance(client, dict)
                    or not all(isinstance(client.get(k), str) and client[k].strip()
                               for k in ('name', 'version'))):
                return _error(seq, -32602, 'Expected protocolVersion, capabilities and clientInfo.')
            result = {'protocolVersion': requested if requested in VERSIONS else VERSIONS[0],
                      'capabilities': {'tools': {'listChanged': False}},
                      'serverInfo': {'name': 'vital-rehearsal-atlas', 'version': '1.0.0-draft'}}
            self.phase = 'negotiated'
        elif method == 'ping':
            result = {}
        elif self.phase != 'ready':
            return _error(seq, -32002, 'Complete initialization first.')
        elif method == 'tools/list':
            result = {'tools': list(tools())}
        elif method == 'tools/call':
            name = params.get('name')
            if not isinstance(name, str) or name not in OPERATIONS:
                return _error(seq, -32602, 'Unknown read-only tool.')
            try:
                value = call(name, params.get('arguments', {}))
                content, failed = json.dumps(value, allow_nan=False), False
            except ContractError as exc:
                content, failed = str(exc), True
            except (ValueError, ImportError):
                content, failed = 'Invalid input or unavailable numerical dependencies.', True
            result = {'content': [{'type': 'text', 'text': content}], 'isError': failed}
        else:
            return _error(seq, -32601, 'Method unavailable.')
        return {'jsonrpc': '2.0', 'id': seq, 'result': result}


def serve():
    session = Session()
    source = sys.stdin.buffer
    while raw := source.readline(MAX_JSON_BYTES + 3):
        # The LF or CRLF delimiter is outside the JSON payload budget.
        payload = raw.removesuffix(b'\n').removesuffix(b'\r') if raw.endswith(b'\n') else raw
        if len(payload) > MAX_JSON_BYTES:
            while raw and not raw.endswith(b'\n'):
                raw = source.readline(MAX_JSON_BYTES + 3)
            response = _error(None, -32700, 'Request too large.')
        else:
            response = session.reply(payload)
        if response is not None:
            print(json.dumps(response, allow_nan=False), flush=True)
    return 0
