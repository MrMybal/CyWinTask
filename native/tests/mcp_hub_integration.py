"""Verify CyMCPHub's own port discovery against real CyWinTask CLI servers."""
import json
import os
import pathlib
import secrets
import subprocess
import tempfile
import urllib.request

root = pathlib.Path(__file__).resolve().parents[2]
cli = pathlib.Path(os.environ.get('CYWINTASK_TEST_DIST', root / 'dist-native')) / 'CyWinTaskCli.exe'
hub = pathlib.Path(os.environ.get('CYMCPHUB_EXE',
    root.parent / 'CyMCPHub' / 'build' / 'sdk-075' / 'CyMCPHubMcp.exe'))
if not hub.is_file():
    raise SystemExit('CyMCPHub unavailable; set CYMCPHUB_EXE to a discovery-capable build')

with tempfile.TemporaryDirectory(prefix='cywintask-hub-test-') as directory:
    workspace = pathlib.Path(directory)
    config = workspace / 'empty.json'
    config.write_text('{"mcpServers":{}}', encoding='utf-8')
    for profile in ('free', 'local_controlled', 'token_only', 'protected'):
        env = dict(os.environ, CYWINTASK_MCP_TOKEN=secrets.token_urlsafe(36))
        server = subprocess.Popen([str(cli), 'serve', '0', '--profile', profile], env=env,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            text=True, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            line = server.stderr.readline()
            assert line.startswith('MCP listening at '), line[:120]
            url = line.removeprefix('MCP listening at ').strip()
            with urllib.request.urlopen(url.removesuffix('/mcp') + '/.well-known/cymcp', timeout=5) as response:
                identity = json.load(response)
            assert identity == {'name': 'CyWinTask', 'version': '0.8.0', 'protocol': 'mcp',
                                'path': '/mcp', 'requiresToken': profile in ('token_only', 'protected')}
            # No --no-port-scan: discovery and listener enumeration belong to the Hub.
            hub_env = dict(os.environ, APPDATA=directory, LOCALAPPDATA=directory,
                           CYMCP_HUB_CONFIG=str(config), CYMCP_HUB_WORKSPACE=directory)
            inventory = subprocess.run([str(hub), '--workspace', directory, '--config', str(config), '--list'],
                env=hub_env, text=True, encoding='utf-8', capture_output=True, timeout=60, check=True)
            entries = json.loads(inventory.stdout)['servers']
            found = [entry for entry in entries if entry.get('connection', {}).get('url') == url]
            assert len(found) == 1, f'Hub did not discover the {profile} endpoint'
            entry = found[0]
            assert entry['serverName'] == 'CyWinTask' and entry['serverVersion'] == '0.8.0', entry
            expected = 'authentication_required' if profile in ('token_only', 'protected') else 'verified'
            assert entry['status'] == expected, entry
            print(f'PASS CyMCPHub port scan: {profile}, CyWinTask 0.8.0, {expected}')
        finally:
            server.terminate()
            server.wait(timeout=5)
