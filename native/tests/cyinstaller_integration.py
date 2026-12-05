"""Real CyWinTask payload: isolated CyInstaller setup, GitHub-mode update and rollback."""
import argparse
import ctypes
from ctypes import wintypes
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import time
import urllib.error
import urllib.request
import uuid

parser = argparse.ArgumentParser()
parser.add_argument('--initial', type=Path, required=True)
parser.add_argument('--next', type=Path, required=True)
parser.add_argument('--engine', type=Path, default=Path(__file__).resolve().parents[3] / 'CyInstaller/build/bin/Release/cyinstall.exe')
args = parser.parse_args()
# An elevated engine deliberately relaunches with the desktop user's environment,
# which would discard the sandbox paths. Exercise user installs without elevation.
if ctypes.windll.shell32.IsUserAnAdmin():
    raise SystemExit('Run this isolated acceptance test without administrator elevation.')
root = Path(__file__).resolve().parents[2]
work = root / 'artifacts' / ('cyinstaller-acceptance-' + uuid.uuid4().hex)
sandbox = work / 'sandbox'
releases = work / 'releases'
initial = json.loads((args.initial / 'update.json').read_text(encoding='utf-8-sig'))['version']
following = json.loads((args.next / 'update.json').read_text(encoding='utf-8-sig'))['version']
repo = releases / 'MrMybal' / 'CyWinTask'
first_release = repo / ('v' + initial)
next_release = repo / ('v' + following)
shutil.copytree(args.initial, first_release)
local = sandbox / 'LocalAppData'
config = local / 'CyWinTask'
config.mkdir(parents=True)
settings = config / 'mcp-access.json'
settings.write_text(json.dumps({'access_profile': 'free', 'preserved_setting': 17}), encoding='utf-8')
history = config / 'chat' / 'history.json'
history.parent.mkdir()
history.write_text('{"messages":["keep user history"]}', encoding='utf-8')
originals = {p: p.read_bytes() for p in (settings, history)}
backup = work / 'data-backup'
shutil.copytree(config, backup)
restored = work / 'restored-data'
shutil.copytree(backup, restored)
assert (restored / 'mcp-access.json').read_bytes() == originals[settings]
assert (restored / 'chat/history.json').read_bytes() == originals[history]
install = local / 'Programs' / 'CyWinTask'
legacy = work / 'legacy-installation'
legacy.mkdir(parents=True)
legacy_marker = legacy / 'legacy-program.txt'
legacy_marker.write_text('previous installation remains separate', encoding='utf-8')
env = dict(os.environ, CYI_SANDBOX=str(sandbox), CYI_RELEASES_DIR=str(releases),
           NO_PROXY='127.0.0.1,localhost',
           CYI_TEST_NO_ELEVATION='1', LOCALAPPDATA=str(local), APPDATA=str(sandbox / 'AppData'),
           CYWINTASK_MCP_CONFIG=str(settings))
env.pop('CYWINTASK_MCP_TOKEN', None)
results = []


def check(condition, message):
    assert condition, message
    results.append(message)
    print('PASS ' + message, flush=True)


def invoke(command, expected=(0,), environment=None, timeout=300):
    process = subprocess.run([str(p) for p in command], env=environment or env,
        capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout)
    events = []
    for line in process.stdout.splitlines():
        try:
            event = json.loads(line)
            if event.get('type') == 'result': events.append(event)
        except (ValueError, AttributeError): pass
    final = events[-1] if events else {}
    if '--json' in [str(p) for p in command]:
        assert final, ('missing CLI result', process.returncode, process.stderr[-1000:])
    assert process.returncode in expected, (process.returncode, final, process.stderr[-1000:])
    return process.returncode, final


def cli(*words, expected=(0,), environment=None):
    return invoke([args.engine, '--json', *words], expected, environment)


def preserved():
    check(all(path.read_bytes() == content for path, content in originals.items()),
          'existing MCP settings and chat history are preserved')
    check(legacy_marker.read_text() == 'previous installation remains separate', 'legacy program directory remains separate and intact')


def wait_for(predicate, seconds=60):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        result = predicate()
        if result: return result
        time.sleep(0.15)
    raise AssertionError('Timed out waiting for ' + getattr(predicate, '__name__', 'condition'))


def applied_result(path):
    # A self-relocating legacy launcher may remain attached to its relaunched GUI.
    # Its final JSON result is the completion contract; never replay the update.
    try:
        for line in reversed(path.read_text(encoding='utf-8').splitlines()):
            try: event = json.loads(line)
            except ValueError: continue
            if not isinstance(event, dict): continue
            if event.get('type') == 'result':
                assert event.get('code') == 0 and event.get('status') == 'ok', event
                return event
    except OSError: pass
    return None


user32 = ctypes.WinDLL('user32', use_last_error=True)
kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
user32.EnumWindows.argtypes = [callback_type, wintypes.LPARAM]
user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
updater_paths = set()


def locate_updater(wait_pid):
    # CyInstaller relocates its UI out of _cyinstall before replacing that folder.
    # Match the exact caller PID and app id, never another application's updater.
    script = ("Get-CimInstance Win32_Process -Filter \"Name='cyinstall-ui.exe'\" | "
        "Where-Object { $_.CommandLine -match 'mrmybal\\.cywintask' -and "
        f"$_.CommandLine -match '--wait-pid[\\\"\\s]+{int(wait_pid)}(?:[\\\"\\s]|$)' "
        "} | ForEach-Object ExecutablePath | ConvertTo-Json -Compress")
    query = subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', script],
        capture_output=True, text=True, timeout=15, env=env)
    if query.stdout.strip():
        paths = json.loads(query.stdout)
        if isinstance(paths, str): paths = [paths]
        updater_paths.update(os.path.normcase(p) for p in paths if p)
    return windows(engine_ui)


def windows(executable):
    found = []
    def visit(window, _):
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(window, ctypes.byref(pid))
        handle = kernel32.OpenProcess(0x1000, False, pid.value)
        if handle:
            length = wintypes.DWORD(32768)
            text = ctypes.create_unicode_buffer(length.value)
            if kernel32.QueryFullProcessImageNameW(handle, 0, text, ctypes.byref(length)):
                path = os.path.normcase(text.value)
                if path == os.path.normcase(str(executable.resolve())) or (executable == engine_ui and path in updater_paths):
                    found.append((window, pid.value))
            kernel32.CloseHandle(handle)
        return True
    user32.EnumWindows(callback_type(visit), 0)
    return found


def close(executable):
    for window, _ in windows(executable): user32.PostMessageW(window, 0x10, 0, 0)


def close_updater():
    # The engine ignores WM_CLOSE while its initial check is running. Retry the
    # ordinary close request once that check finishes, as the Later choice does.
    close(engine_ui)
    return not windows(engine_ui)


def available_port():
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0))
        return probe.getsockname()[1]


rpc_gateways = {}
def rpc(port, name):
    protocol = '2026-07-28'
    url = f'http://127.0.0.1:{port}/mcp'
    if port not in rpc_gateways:
        discovery = {'jsonrpc':'2.0','id':0,'method':'tools/list','params':{'_meta':{
            'io.modelcontextprotocol/protocolVersion':protocol,'io.modelcontextprotocol/clientCapabilities':{}}}}
        try:
            with urllib.request.urlopen(urllib.request.Request(url, json.dumps(discovery).encode(),
                {'Content-Type':'application/json','MCP-Protocol-Version':protocol,'Mcp-Method':'tools/list'}), timeout=3) as response:
                rpc_gateways[port] = any(t['name'] == 'cy_tools_call' for t in json.load(response)['result']['tools'])
        except (OSError, ValueError, KeyError): return None
    arguments = {}
    if rpc_gateways[port]:
        name, arguments = 'cy_tools_call', {'name': name, 'arguments': arguments}
    request = {'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call', 'params': {
        'name': name, 'arguments': arguments, '_meta': {'io.modelcontextprotocol/protocolVersion': protocol,
        'io.modelcontextprotocol/clientCapabilities': {}}}}
    headers = {'Content-Type': 'application/json', 'MCP-Protocol-Version': protocol,
               'Mcp-Method': 'tools/call', 'Mcp-Name': name}
    try:
        with urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{port}/mcp',
            json.dumps(request).encode(), headers), timeout=3) as response:
            result = json.load(response)['result']
            if result.get('isError'):
                # The updater may replace the pre-gateway binary on this same port.
                rpc_gateways.pop(port, None)
                return None
            return result.get('structuredContent')
    except (OSError, ValueError, KeyError): return None


app = install / 'CyWinTask.exe'
engine_ui = install / '_cyinstall/cyinstall-ui.exe'
owned = []
try:
    # The occupied destination is refused before any existing files are touched.
    occupied = sandbox / 'occupied'
    occupied.mkdir(parents=True)
    sentinel = occupied / 'existing.txt'
    sentinel.write_text('must survive', encoding='utf-8')
    code, _ = cli('install', '--manifest', first_release / 'cyinstaller.json', '--payload',
        first_release / f'CyWinTask-{initial}-win-x64.zip', '--version', initial,
        '--dir', occupied, expected=tuple(range(1, 100)))
    check(code != 0 and sentinel.read_text() == 'must survive', 'occupied destination is refused without cleanup')

    setup = first_release / f'CyWinTask-{initial}-win-x64-setup.exe'
    invoke([setup, '--silent', '--dir', install, '--log', work / 'setup.log'])
    check(app.is_file() and engine_ui.is_file() and (install / '_cyinstall/app-install.json').is_file(),
          'offline setup installs the real app, engine and registration')
    cli('verify', '--app', 'mrmybal.cywintask')
    preserved()
    code, _ = invoke([setup, '--silent'], expected=tuple(range(1, 100)))
    check(code != 0, 'a repeated initial setup recognizes an existing managed installation')

    # Start the actual GUI; its service must use startup/confirm and detect the next release.
    shutil.copytree(args.next, next_release)
    port = available_port()
    gui = subprocess.Popen([str(app), '--assistant', '--mcp-local', str(port)], env=env)
    owned.append(gui)
    state = wait_for(lambda: rpc(port, 'ui.state'))
    def update_available():
        state = rpc(port, 'ui.state')
        if state and state['updater']['phase'] == 'error': raise AssertionError(state['updater'])
        return state if state and state['updater']['phase'] == 'available' else None
    state = wait_for(update_available)
    check(state['app_version'] == initial and state['updater']['managed'],
          'real GUI recognizes its installation and checks the GitHub-mode next release in the background')
    check('process_count' in wait_for(lambda: rpc(port, 'system.summary')), 'managed installation retains real MCP business calls')
    close(app)
    gui.wait(timeout=60)

    # CyInstaller 0.1.0 refuses a second scope for an already installed app id.
    # It must not silently move the existing installation or its data.
    machine_dir = sandbox / 'ProgramFiles' / 'CyWinTask'
    machine_app = machine_dir / 'CyWinTask.exe'
    code, _ = cli('--scope', 'machine', 'install', '--manifest', next_release / 'cyinstaller.json',
        '--payload', next_release / f'CyWinTask-{following}-win-x64.zip', '--version', following,
        '--dir', machine_dir, expected=(18,))
    check(code == 18 and app.is_file() and not machine_app.exists(), 'second-scope install is refused without changing the existing installation')

    # Opening the installed update window does not close the calling app (Later/close).
    port = available_port()
    gui = subprocess.Popen([str(app), '--assistant', '--mcp-local', str(port), '--check-updates'], env=env)
    owned.append(gui)
    wait_for(lambda: locate_updater(gui.pid))
    check(gui.poll() is None, 'opening CyInstaller update UI keeps the application running')
    check(wait_for(lambda: rpc(port, 'ui.state'))['updater']['busy'], 'relocated updater window remains tracked without concurrent checks')
    close(engine_ui)
    wait_for(close_updater)
    check(gui.poll() is None and wait_for(lambda: rpc(port, 'ui.state')), 'Later/closing the updater leaves CyWinTask usable')
    close(app)
    gui.wait(timeout=60)

    # GitHub mode has no .sig; application identity is still mandatory.
    metadata = next_release / 'update.json'
    authentic_metadata = metadata.read_bytes()
    altered_metadata = json.loads(authentic_metadata)
    altered_metadata['app_id'] = 'example.unrelated'
    metadata.write_text(json.dumps(altered_metadata), encoding='utf-8')
    code, _ = cli('check', '--app', 'mrmybal.cywintask', expected=tuple(range(1, 100)))
    check(code != 0, 'altered application identity is rejected in GitHub mode')
    metadata.write_bytes(authentic_metadata)

    # The engine is responsible for the offline cache; the app does not invent a result.
    cli('check', '--app', 'mrmybal.cywintask', expected=(100, 102))
    offline_env = dict(env, CYI_RELEASES_DIR=str(work / 'unreachable-releases'))
    _, cached = cli('check', '--app', 'mrmybal.cywintask', expected=(100, 102), environment=offline_env)
    check(cached.get('offline') is True, 'offline checks preserve the verified cached result and offline status')

    payload = next_release / f'CyWinTask-{following}-win-x64.zip'
    cache = sandbox / 'LocalAppData/CyInstaller/apps/mrmybal.cywintask/cache'
    for cached_payload in cache.glob(payload.name + '*'):
        assert cached_payload.resolve().is_relative_to(sandbox.resolve())
        if cached_payload.is_file(): cached_payload.unlink()
    original_payload = payload.read_bytes()
    payload.write_bytes(b'corrupt package')
    code, _ = cli('update', '--app', 'mrmybal.cywintask', '--download-only', expected=tuple(range(1, 100)))
    check(code != 0, 'invalid payload integrity is rejected')
    payload.write_bytes(original_payload)
    _, ready = cli('update', '--app', 'mrmybal.cywintask', '--download-only', expected=(102,))
    check(ready.get('code') == 102, 'GitHub-mode update downloads and verifies through the engine')

    # Hold a real GUI open; --wait-pid must wait for normal closure, then relaunch.
    port = available_port()
    gui = subprocess.Popen([str(app), '--assistant', '--mcp-local', str(port)], env=env)
    owned.append(gui)
    wait_for(lambda: rpc(port, 'ui.state'))
    apply = subprocess.Popen([str(args.engine), '--json', 'update', '--app', 'mrmybal.cywintask',
        '--apply', '--wait-pid', str(gui.pid), '--relaunch', '--relaunch-args',
        f'--assistant --mcp-local {port}'], env=env,
        stdout=(work / 'installed-apply.jsonl').open('w', encoding='utf-8'), stderr=subprocess.STDOUT)
    owned.append(apply)
    time.sleep(0.7)
    check(apply.poll() is None and gui.poll() is None, 'update waits for the running application')
    close(app)
    gui.wait(timeout=60)
    check(wait_for(lambda: applied_result(work / 'installed-apply.jsonl'), 300)['version'] == following,
          'engine applies the update after graceful closure')
    state = wait_for(lambda: rpc(port, 'ui.state'), 45)
    check(state['app_version'] == following and state['updater']['updated_from'] == initial,
          'updated real GUI relaunches with --cy-updated-from')
    pending = sandbox / 'LocalAppData/CyInstaller/apps/mrmybal.cywintask/startup.json'
    wait_for(lambda: not pending.exists())
    check(not pending.exists(), 'healthy real GUI confirms startup through CyInstaller')
    close(app)
    wait_for(lambda: not windows(app))
    preserved()
    cli('verify', '--app', 'mrmybal.cywintask')

    # Roll back, update without launching, and exceed startup attempts to test the 103 relay.
    cli('rollback', '--app', 'mrmybal.cywintask')
    _, info = cli('info', '--app', 'mrmybal.cywintask')
    check(json.loads((install / '_cyinstall/app-install.json').read_text())['version'] == initial,
          'rollback restores the previous real application')
    cli('update', '--app', 'mrmybal.cywintask', '--apply')
    for _ in range(3): cli('startup', '--app', 'mrmybal.cywintask')
    gui = subprocess.Popen([str(app)], env=env)
    owned.append(gui)
    wait_for(lambda: locate_updater(gui.pid))
    check(gui.wait(timeout=60) == 0, 'startup code 103 opens rollback UI and closes CyWinTask normally')
    close(engine_ui)
    wait_for(close_updater)
    cli('rollback', '--app', 'mrmybal.cywintask')
    preserved()

    # The real user data is kept on uninstall. Only sandbox integration is registered.
    cli('uninstall', '--app', 'mrmybal.cywintask', '--clean', '--keep', 'config,data', '--yes')
    check(not app.exists(), 'managed uninstall removes application files')
    preserved()
    check((backup / 'mcp-access.json').read_bytes() == originals[settings], 'independent pre-migration data backup is intact')
    check((restored / 'chat/history.json').read_bytes() == originals[history], 'external data backup can be restored')

    # Machine scope is exercised separately using the engine's official sandbox.
    cli('--scope', 'machine', 'install', '--manifest', next_release / 'cyinstaller.json',
        '--payload', next_release / f'CyWinTask-{following}-win-x64.zip', '--version', following, '--dir', machine_dir)
    machine_port = available_port()
    machine_gui = subprocess.Popen([str(machine_app), '--assistant', '--mcp-local', str(machine_port)], env=env)
    owned.append(machine_gui)
    wait_for(lambda: rpc(machine_port, 'ui.state'))
    def machine_ready():
        state = rpc(machine_port, 'ui.state')
        if state and state['updater']['error']: raise AssertionError(state['updater'])
        return state if state and state['ready'] and state['updater']['phase'] == 'ready' and not state['updater']['busy'] else None
    machine_state = wait_for(machine_ready)
    check(machine_state['app_version'] == following and machine_state['updater']['managed'], 'machine installation starts and uses the explicit machine scope')
    close(machine_app)
    machine_gui.wait(timeout=60)
    cli('--scope', 'machine', 'uninstall', '--app', 'mrmybal.cywintask', '--clean', '--keep', 'config,data', '--yes')
    preserved()

    import zipfile
    invoke([setup, '--silent', '--dir', install, '--log', work / 'setup-portable-isolation.log'])
    installed_before = {p.relative_to(install):hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in install.rglob('*') if p.is_file()}
    portable_a, portable_b = work / 'portable-A', work / 'portable-B'
    for copy in (portable_a, portable_b):
        with zipfile.ZipFile(first_release / f'CyWinTask-{initial}-win-x64-portable.zip') as archive:
            for entry in archive.infolist():
                assert (copy / entry.filename).resolve().is_relative_to(copy.resolve())
            archive.extractall(copy)
        (copy / 'UserData/config').mkdir(parents=True, exist_ok=True)
        (copy / 'UserData/data').mkdir(parents=True, exist_ok=True)
        (copy / 'UserData/config/mcp-access.json').write_text(json.dumps({'access_profile':'free','copy':copy.name}), encoding='utf-8')
        (copy / 'UserData/config/ui.json').write_text('{"french":0,"zoom_percent":130}', encoding='utf-8')
        (copy / 'UserData/data/history.json').write_text(json.dumps({'messages':[copy.name]}), encoding='utf-8')
    other_before = {p.relative_to(portable_b):p.read_bytes() for p in portable_b.rglob('*') if p.is_file()}
    portable_env = dict(env)
    portable_env.pop('CYWINTASK_MCP_CONFIG', None)
    portable_port = available_port()
    portable_app = portable_a / 'CyWinTask.exe'
    portable_gui = subprocess.Popen([str(portable_app),'--assistant','--mcp-local',str(portable_port)], env=portable_env)
    owned.append(portable_gui)
    state = wait_for(lambda: rpc(portable_port, 'ui.state'))
    check(state['updater']['managed'], 'real portable GUI recognizes its own relative receipt')
    check(state['scale_percent'] == 130, 'portable UI loads its local settings independently of the registry')
    wait_for(lambda: rpc(portable_port, 'ui.state')['updater']['phase'] == 'available')
    local_engine = portable_a / '_cyinstall/cyinstall.exe'
    invoke([local_engine, '--json', 'update', '--download-only'], expected=(102,), environment=portable_env)
    apply = subprocess.Popen([str(local_engine),'--json','update','--apply','--wait-pid',str(portable_gui.pid),
        '--relaunch','--relaunch-args',f'--assistant --mcp-local {portable_port}'], env=portable_env,
        stdout=(work / 'portable-apply.jsonl').open('w', encoding='utf-8'), stderr=subprocess.STDOUT)
    owned.append(apply)
    time.sleep(0.7)
    check(apply.poll() is None, 'portable updater waits for normal application closure')
    close(portable_app); portable_gui.wait(timeout=60)
    check(wait_for(lambda: applied_result(work / 'portable-apply.jsonl'), 300)['version'] == following,
          'own portable engine applies its portable payload')
    state = wait_for(lambda: rpc(portable_port, 'ui.state'), 45)
    check(state['app_version'] == following and state['updater']['updated_from'] == initial,
          'portable relaunch has the new version and --cy-updated-from')
    wait_for(lambda: not (portable_a / '_cyinstall/state/startup.json').exists())
    close(portable_app); wait_for(lambda: not windows(portable_app))
    check(apply.wait(timeout=60) == 0, 'portable relay exits after its relaunched application closes')
    check(json.loads((portable_a / 'UserData/data/history.json').read_text())['messages'] == ['portable-A'],
          'portable update preserves local history')
    check(json.loads((portable_a / 'UserData/config/mcp-access.json').read_text())['copy'] == 'portable-A',
          'portable update preserves local MCP settings')
    check(all((portable_b / p).read_bytes() == content for p, content in other_before.items()),
          'updating portable A does not modify portable B')
    check(all(hashlib.sha256((install / p).read_bytes()).hexdigest() == digest for p, digest in installed_before.items()),
          'portable update does not modify a distinct installed copy')
    preserved()
    moved = work / 'portable déplacé é'
    assert portable_a.resolve().is_relative_to(work.resolve()) and moved.resolve().is_relative_to(work.resolve())
    shutil.move(str(portable_a), str(moved))
    moved_engine = moved / '_cyinstall/cyinstall.exe'
    invoke([moved_engine, '--json', 'info'], environment=portable_env)
    invoke([moved_engine, '--json', 'rollback'], environment=portable_env)
    moved_app = moved / 'CyWinTask.exe'; port = available_port()
    moved_gui = subprocess.Popen([str(moved_app),'--assistant','--mcp-local',str(port)], env=portable_env)
    owned.append(moved_gui)
    state = wait_for(lambda: rpc(port, 'ui.state'))
    check(state['app_version'] == initial and state['updater']['managed'],
          'relocated portable rolls back and starts independently')
    check(state['scale_percent'] == 130, 'relocated portable retains its own UI settings')
    close(moved_app); moved_gui.wait(timeout=60)
    check(json.loads((moved / 'UserData/data/history.json').read_text())['messages'] == ['portable-A'],
          'portable rollback and relocation preserve history')
    cli('uninstall', '--app', 'mrmybal.cywintask', '--clean', '--keep', 'config,data', '--yes')

    legacy_release = root / 'artifacts/releases/0.12.0-cyinstaller-complete'
    if legacy_release.is_dir():
        signed_env = dict(env, CYI_SANDBOX=str(work / 'signed-sandbox'),
                          LOCALAPPDATA=str(work / 'signed-sandbox/LocalAppData'))
        signed_dir = work / 'signed-install'
        invoke([args.engine, '--json', 'install', '--manifest', legacy_release / 'cyinstaller.json',
                '--payload', legacy_release / 'CyWinTask-0.12.0-win-x64.zip', '--version', '0.12.0',
                '--dir', signed_dir], environment=signed_env)
        receipt = json.loads((signed_dir / '_cyinstall/app-install.json').read_text())
        check(receipt['app_id'] == 'mrmybal.cywintask', 'experimental signed installation retains the same permanent identity')
        code, _ = invoke([args.engine, '--json', 'check', '--app', 'mrmybal.cywintask'],
                         expected=tuple(range(1, 100)), environment=signed_env)
        check(code != 0, 'an experimental Ed25519 installation refuses the GitHub trust downgrade')
        invoke([args.engine, '--json', 'uninstall', '--app', 'mrmybal.cywintask', '--clean',
                '--keep', 'config,data', '--yes'], environment=signed_env)
finally:
    close(app)
    if 'machine_app' in globals(): close(machine_app)
    close(engine_ui)
    for process in owned:
        if process.poll() is None:
            try: process.wait(timeout=30)
            except subprocess.TimeoutExpired:
                process.terminate()
                process.wait(timeout=20)
    (work / 'results.json').write_text(json.dumps({'passed': results, 'initial': initial,
        'next': following, 'sandbox': str(sandbox)}, indent=2), encoding='utf-8')
    print('Acceptance artifacts: ' + str(work), flush=True)
