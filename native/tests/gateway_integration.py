"""Exercise the installed application's deferred tools over one persistent MCP connection."""
import argparse
import json
import os
import pathlib
import queue
import subprocess
import tempfile
import threading

parser = argparse.ArgumentParser()
parser.add_argument('--code-mode', action='store_true')
parser.add_argument('--defaults', action='store_true', help='Use the shipped defaults without an environment configuration')
parser.add_argument('--without-module', action='store_true', help='Verify an explicit refusal when Code Mode was not compiled')
options = parser.parse_args()
root = pathlib.Path(__file__).resolve().parents[2]
cli = pathlib.Path(os.environ.get('CYWINTASK_TEST_DIST', root / 'dist-native')) / 'CyWinTaskCli.exe'

with tempfile.TemporaryDirectory(prefix='cywintask-gateway-') as directory:
    config = pathlib.Path(directory) / 'tools.json'
    config.write_text(json.dumps({'code_mode': options.code_mode, 'documentation': {'enabled': True}}), encoding='utf-8')
    env = dict(os.environ, CYWINTASK_TOOLS_CONFIG=str(config))
    if options.defaults:
        env.pop('CYWINTASK_TOOLS_CONFIG', None)
    process = subprocess.Popen([str(cli), 'mcp'], env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True, encoding='utf-8', bufsize=1,
                               creationflags=subprocess.CREATE_NO_WINDOW)
    responses = queue.Queue()
    threading.Thread(target=lambda: [responses.put(json.loads(line)) for line in process.stdout], daemon=True).start()
    request_id = 0

    def rpc(method, params):
        global request_id
        request_id += 1
        params = dict(params, _meta={'io.modelcontextprotocol/protocolVersion': '2026-07-28',
                                    'io.modelcontextprotocol/clientCapabilities': {}})
        process.stdin.write(json.dumps({'jsonrpc': '2.0', 'id': request_id, 'method': method, 'params': params}) + '\n')
        process.stdin.flush()
        while True:
            reply = responses.get(timeout=60)
            if reply.get('id') == request_id:
                assert 'error' not in reply, reply
                return reply['result']

    def tool(name, args=None):
        result = rpc('tools/call', {'name': name, 'arguments': args or {}})
        assert not result.get('isError'), result
        return result.get('structuredContent', result)

    try:
        rpc('server/discover', {})
        names = {t['name'] for t in rpc('tools/list', {})['tools']}
        assert len(names) == (6 if options.code_mode else 5), names
        categories = tool('cy_tools_search', {'view': 'categories'})
        assert categories['total_functions'] == 7 and categories['total_categories'] == 3, categories
        selected = tool('cy_tools_search', {'category': 'process', 'query': 'PID'})
        assert 'process.get' in {t['name'] for t in selected['tools']}
        assert 'pid' in json.dumps(tool('cy_tools_describe', {'name': 'process.get'}))
        summary = tool('cy_tools_call', {'name': 'system.summary'})
        assert summary['process_count'] > 0
        grep = {'text': 'pid', 'limit': 1, 'context_lines': 1}
        page = tool('cy_tools_call', {'name': 'process.list', 'arguments': {'limit': 5}, 'grep': grep})
        assert page['matches'] and page['matches'][0]['before']
        uri = page['resource']['uri']
        while not page['complete']:
            page = tool('cy_resources_grep', dict(grep, uri=uri, cursor=page['nextCursor']))
        assert tool('cy_resources_read', {'uri': uri})
        documents = tool('cy_tools_search', {'view': 'documentation'})
        by_id = {d['id']: d for d in documents['documentation']}
        assert documents['total_documents'] == 4
        assert by_id['manual']['format'] == 'cydoc' and not by_id['manual']['readable']
        for doc_id in ('ai-guide', 'manual-en', 'manual-fr'):
            assert by_id[doc_id]['readable'], by_id[doc_id]
            assert tool('cy_resources_read', {'uri': by_id[doc_id]['uri']})
        if options.code_mode:
            result = tool('cy_tools_execute', {'code': "const s = await tools.call('system.summary', {});"
                "const p = await tools.call('process.list', {limit:2});"
                "return {count:s.process_count,selected:p.items.map(p=>({pid:p.pid,name:p.name}))};"})
            assert result['calls'] == 2 and result['result']['count'] > 0
            assert len(result['result']['selected']) <= 2
        if options.without_module:
            config.write_text('{"code_mode":true}', encoding='utf-8')
            unsupported = subprocess.run([str(cli), 'invoke', 'cy_tools_execute', '{"code":"return 1;"}'],
                                         env=env, text=True, encoding='utf-8', capture_output=True, timeout=60)
            assert unsupported.returncode == 1, unsupported.stdout
            assert json.loads(unsupported.stderr)['error']['code'] == 'Unsupported', unsupported.stderr
        print(f'PASS installed gateway code_mode={options.code_mode}: discovery, categories, schema, call, grep pages, documentation, chain')
    finally:
        process.terminate()
        process.wait(timeout=60)
