import io
import json
import unittest
import urllib.error
import urllib.request
from unittest import mock

import mcp_kit
from mcp_kit import KitError, PROTOCOL, handle, load, make_request, serve

SPEC = {
    'openapi': '3.0.0',
    'servers': [{'url': 'https://api.example.com/v1'}],
    'paths': {
        '/pets/{id}': {
            'get': {'operationId': 'get pet',
                    'parameters': [{'name': 'id', 'in': 'path', 'required': True}]}},
        '/pets': {
            'get': {'operationId': 'list_pets',
                    'parameters': [{'name': 'limit', 'in': 'query'}]},
            'post': {'operationId': 'add_pet',
                     'requestBody': {'content': {'application/json': {'schema': {'type': 'object'}}}}}}}}
TEXT = json.dumps(SPEC)
BASE, TOOLS = load(TEXT)


def tool(name):
    return [t for t in TOOLS if t['name'] == name][0]


class FakeResp:
    def __init__(self, data, status=200):
        self._data = data
        self.status = status

    def read(self, n=-1):
        return self._data if n < 0 else self._data[:n]

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class KitTests(unittest.TestCase):
    def test_tools_are_named_and_listed(self):
        names = [t['name'] for t in TOOLS]
        self.assertIn('get_pet', names)
        self.assertIn('list_pets', names)
        self.assertIn('add_pet', names)

    def test_tools_list_reply(self):
        reply = handle({'jsonrpc': '2.0', 'id': 9, 'method': 'tools/list'}, BASE, TOOLS, '')
        names = [t['name'] for t in reply['result']['tools']]
        self.assertEqual(sorted(names), ['add_pet', 'get_pet', 'list_pets'])

    def test_http_base_is_refused(self):
        bad = dict(SPEC, servers=[{'url': 'http://api.example.com'}])
        with self.assertRaises(KitError):
            load(json.dumps(bad))

    def test_invalid_json_is_refused(self):
        with self.assertRaises(KitError):
            load('{not json')

    def test_path_value_is_quoted(self):
        req = make_request(BASE, tool('get_pet'), {'id': 'a/b c'})
        self.assertEqual(req.full_url, 'https://api.example.com/v1/pets/a%2Fb%20c')
        self.assertEqual(req.get_method(), 'GET')

    def test_dot_segments_are_refused(self):
        with self.assertRaises(KitError):
            make_request(BASE, tool('get_pet'), {'id': '..'})

    def test_missing_required_argument(self):
        with self.assertRaises(KitError):
            make_request(BASE, tool('get_pet'), {})

    def test_query_and_token(self):
        req = make_request(BASE, tool('list_pets'), {'limit': 5}, 'tok')
        self.assertEqual(req.full_url, 'https://api.example.com/v1/pets?limit=5')
        self.assertEqual(req.get_header('Authorization'), 'Bearer tok')

    def test_body_is_sent_as_json(self):
        req = make_request(BASE, tool('add_pet'), {'body': {'name': 'Rex'}})
        self.assertEqual(req.get_method(), 'POST')
        self.assertEqual(json.loads(req.data.decode('utf-8')), {'name': 'Rex'})

    def test_initialize(self):
        reply = handle({'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {}}, BASE, TOOLS, '')
        self.assertEqual(reply['result']['protocolVersion'], PROTOCOL)

    def test_notification_gets_no_reply(self):
        self.assertIsNone(handle({'jsonrpc': '2.0', 'method': 'notifications/initialized'}, BASE, TOOLS, ''))

    def test_unknown_tool_and_method(self):
        reply = handle({'jsonrpc': '2.0', 'id': 2, 'method': 'tools/call', 'params': {'name': 'nope'}}, BASE, TOOLS, '')
        self.assertEqual(reply['error']['code'], -32602)
        reply = handle({'jsonrpc': '2.0', 'id': 3, 'method': 'unknown'}, BASE, TOOLS, '')
        self.assertEqual(reply['error']['code'], -32601)

    def test_missing_argument_is_a_tool_error_without_network(self):
        reply = handle({'jsonrpc': '2.0', 'id': 4, 'method': 'tools/call',
                        'params': {'name': 'get_pet', 'arguments': {}}}, BASE, TOOLS, '')
        self.assertTrue(reply['result']['isError'])

    def test_serve_skips_blank_lines_and_reports_bad_json(self):
        out = []
        serve(['{bad', '', json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'ping'})],
              out.append, BASE, TOOLS, '')
        self.assertEqual(len(out), 2)
        self.assertIn('-32700', out[0])
        self.assertIn('"result"', out[1])

    def test_run_tool_success(self):
        req = make_request(BASE, tool('list_pets'), {})
        with mock.patch.object(mcp_kit.OPENER, 'open', return_value=FakeResp(b'[]')):
            good, text = mcp_kit.run_tool(req)
        self.assertTrue(good)
        self.assertEqual(text, 'HTTP 200\n[]')

    def test_run_tool_truncates(self):
        req = make_request(BASE, tool('list_pets'), {})
        big = b'a' * (mcp_kit.MAX_BYTES + 10)
        with mock.patch.object(mcp_kit.OPENER, 'open', return_value=FakeResp(big)):
            good, text = mcp_kit.run_tool(req)
        self.assertTrue(good)
        self.assertIn('[truncated at 200 KB]', text)

    def test_run_tool_http_error(self):
        req = make_request(BASE, tool('list_pets'), {})
        err = urllib.error.HTTPError('https://x', 404, 'nf', {}, io.BytesIO(b'missing'))
        with mock.patch.object(mcp_kit.OPENER, 'open', side_effect=err):
            good, text = mcp_kit.run_tool(req)
        self.assertFalse(good)
        self.assertIn('HTTP 404', text)
        self.assertIn('missing', text)

    def test_run_tool_network_error(self):
        req = make_request(BASE, tool('list_pets'), {})
        with mock.patch.object(mcp_kit.OPENER, 'open', side_effect=OSError('down')):
            good, text = mcp_kit.run_tool(req)
        self.assertFalse(good)
        self.assertIn('Network error', text)

    def test_redirect_is_not_followed(self):
        handler = mcp_kit.NoRedirect()
        req = urllib.request.Request('https://a.example.com')
        self.assertIsNone(handler.redirect_request(req, None, 302, 'Found', {}, 'https://b.example.com'))

    def test_fetch_spec(self):
        with mock.patch.object(mcp_kit.OPENER, 'open', return_value=FakeResp(b'{}')):
            self.assertEqual(mcp_kit.fetch_spec('https://x.example.com/o.json'), '{}')
        with mock.patch.object(mcp_kit.OPENER, 'open', side_effect=OSError('down')):
            with self.assertRaises(KitError):
                mcp_kit.fetch_spec('https://x.example.com/o.json')
        big = b'a' * (mcp_kit.MAX_BYTES + 1)
        with mock.patch.object(mcp_kit.OPENER, 'open', return_value=FakeResp(big)):
            with self.assertRaises(KitError):
                mcp_kit.fetch_spec('https://x.example.com/o.json')

    def test_main_refuses_http_address(self):
        with mock.patch('sys.stderr', new=io.StringIO()):
            self.assertEqual(mcp_kit.main(['http://x.example.com/o.json']), 2)

    def test_main_reports_bad_spec(self):
        with mock.patch('sys.stderr', new=io.StringIO()):
            with mock.patch.object(mcp_kit, 'fetch_spec', return_value='{bad'):
                self.assertEqual(mcp_kit.main(['https://x.example.com/o.json']), 1)

    def test_main_serves(self):
        line = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'ping'}) + '\n'
        out = io.StringIO()
        with mock.patch.object(mcp_kit, 'fetch_spec', return_value=TEXT):
            with mock.patch('sys.stdin', new=io.StringIO(line)):
                with mock.patch('sys.stdout', new=out):
                    self.assertEqual(mcp_kit.main(['https://x.example.com/o.json']), 0)
        self.assertIn('"result"', out.getvalue())


if __name__ == '__main__':
    unittest.main()
