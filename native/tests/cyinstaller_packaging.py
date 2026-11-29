"""Real same-version packaging checks: canonical/custom folders and existing paths."""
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
import urllib.request
import uuid
import winreg

parser = argparse.ArgumentParser()
parser.add_argument('--release', type=Path, required=True)
parser.add_argument('--previous', type=Path, required=True)
parser.add_argument('--engine', type=Path, required=True)
args = parser.parse_args()
if ctypes.windll.shell32.IsUserAnAdmin():
    raise SystemExit('Run the isolated user-scope test without elevation.')
root = Path(__file__).resolve().parents[2]
work = root / 'artifacts' / ('packaging-acceptance-' + uuid.uuid4().hex)
release, previous, engine = args.release.resolve(), args.previous.resolve(), args.engine.resolve()
manifest = json.loads((release / 'cyinstaller.json').read_text(encoding='utf-8'))
old_manifest = json.loads((previous / 'cyinstaller.json').read_text(encoding='utf-8'))
version = json.loads((release / 'update.json').read_text(encoding='utf-8'))['version']
assert version == json.loads((previous / 'update.json').read_text(encoding='utf-8'))['version'] == '0.12.0'
for field in ('app', 'source', 'paths', 'portable', 'signing'):
    assert manifest[field] == old_manifest[field], field
assert manifest['app']['name'] == 'CyWinTask' and manifest['install']['allow_custom_dir']
assert 'default_dir' not in json.loads((root / '.cyinstaller/cyinstaller.json').read_text(encoding='utf-8'))['install']
for value in manifest['install'].get('default_dir', {}).values():
    assert value.replace('\\', '/').rstrip('/').split('/')[-1] in ('CyWinTask', '{app.name}')
pin = json.loads((root / 'packaging/CyInstaller-source.json').read_text(encoding='utf-8'))
assert hashlib.sha256(engine.read_bytes()).hexdigest() == pin['files']['cyinstall.exe']
mirror = work / 'releases' / 'MrMybal' / 'CyWinTask' / ('v' + version)
shutil.copytree(release, mirror)
os.environ['NO_PROXY'] = '127.0.0.1,localhost'
results, applications, processes = [], set(), []
user32, kernel32 = ctypes.windll.user32, ctypes.windll.kernel32
callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
user32.EnumWindows.argtypes = [callback_type, wintypes.LPARAM]
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]

def check(condition, message):
    assert condition, message
    results.append(message)
    print('PASS ' + message, flush=True)

def invoke(command, env, expected=(0,)):
    completed = subprocess.run([str(p) for p in command], env=env, capture_output=True,
        text=True, encoding='utf-8', errors='replace', timeout=600)
    events = []
    for line in completed.stdout.splitlines():
        try:
            event = json.loads(line)
            if event.get('type') == 'result': events.append(event)
        except (ValueError, AttributeError): pass
    result = events[-1] if events else {}
    assert completed.returncode in expected, (completed.returncode, result, completed.stderr[-1000:])
    return completed.returncode, result

def environment(name):
    sandbox = work / name
    local = sandbox / 'LocalAppData'
    config = local / 'CyWinTask/mcp-access.json'
    history = local / 'CyWinTask/chat/history.json'
    history.parent.mkdir(parents=True)
    config.write_text('{"access_profile":"free","retained":17}')
    history.write_text('{"messages":["preserved packaging test"]}')
    env = dict(os.environ, CYI_SANDBOX=str(sandbox), CYI_RELEASES_DIR=str(work / 'releases'),
        CYI_TEST_NO_ELEVATION='1', LOCALAPPDATA=str(local), APPDATA=str(sandbox / 'AppData'),
        CYWINTASK_MCP_CONFIG=str(config))
    env.pop('CYWINTASK_MCP_TOKEN', None)
    return sandbox, env, {p:p.read_bytes() for p in (config, history)}

def preserved(originals):
    check(all(p.read_bytes() == data for p, data in originals.items()), 'settings and history remain byte-for-byte intact')

def receipt(folder):
    return json.loads((folder / '_cyinstall/app-install.json').read_text(encoding='utf-8'))

def windows(executable):
    found = []
    def visit(window, _):
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(window, ctypes.byref(pid))
        handle = kernel32.OpenProcess(0x1000, False, pid.value)
        if handle:
            length = wintypes.DWORD(32768)
            path = ctypes.create_unicode_buffer(length.value)
            if kernel32.QueryFullProcessImageNameW(handle, 0, path, ctypes.byref(length)):
                if os.path.normcase(path.value) == os.path.normcase(str(executable)):
                    found.append(window)
            kernel32.CloseHandle(handle)
        return True
    user32.EnumWindows(callback_type(visit), 0)
    return found

def close(executable):
    for window in windows(executable): user32.PostMessageW(window, 0x10, 0, 0)

def start_and_close(folder, env):
    app = folder / 'CyWinTask.exe'
    applications.add(app)
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0)); port = probe.getsockname()[1]
    process = subprocess.Popen([str(app), '--assistant', '--mcp-local', str(port)], env=env)
    processes.append(process)
    request = {'jsonrpc':'2.0','id':1,'method':'tools/call','params':{'name':'ui.state','arguments':{},
        '_meta':{'io.modelcontextprotocol/protocolVersion':'2026-07-28','io.modelcontextprotocol/clientCapabilities':{}}}}
    headers = {'Content-Type':'application/json','MCP-Protocol-Version':'2026-07-28',
        'Mcp-Method':'tools/call','Mcp-Name':'ui.state'}
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        assert process.poll() is None, 'Application exited before initialization'
        try:
            with urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{port}/mcp',
                json.dumps(request).encode(), headers), timeout=3) as response:
                state = json.load(response)['result']['structuredContent']
            if state['ready'] and not state['updater']['busy']:
                assert state['app_version'] == version and state['updater']['managed'], state
                assert not state['updater']['error'], state['updater']
                check(True, 'actual installed application starts, collects and uses its own updater')
                close(app); check(process.wait(timeout=30) == 0, 'application closes normally')
                return
        except (OSError, ValueError, KeyError): pass
        time.sleep(.2)
    raise AssertionError('Application initialization timed out')

def integration(folder, sandbox, env, scope='user'):
    hive = 'HKCU' if scope == 'user' else 'HKLM'
    key = f'Software\\CyInstaller-Sandbox\\{hive}\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\mrmybal.cywintask'
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key, 0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as handle:
        check(winreg.QueryValueEx(handle, 'DisplayName')[0] == 'CyWinTask', 'uninstall display name is the real product name')
        check(Path(winreg.QueryValueEx(handle, 'InstallLocation')[0]).resolve() == folder, 'registration points at the actual installation')
    menu = sandbox / ('StartMenu' if scope == 'user' else 'CommonStartMenu') / 'CyWinTask.lnk'
    check(menu.is_file(), 'Start menu shortcut keeps the product name')
    script = "[Console]::OutputEncoding=[Text.Encoding]::UTF8; $shell=New-Object -ComObject WScript.Shell; $shell.CreateShortcut($env:CYWINTASK_TEST_LINK).TargetPath | ConvertTo-Json -Compress"
    value = subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',script],
        env=dict(env, CYWINTASK_TEST_LINK=str(menu)), capture_output=True, text=True, encoding='utf-8', check=True)
    check(Path(json.loads(value.stdout.lstrip('\ufeff').strip())).resolve() == folder / 'CyWinTask.exe', 'shortcut targets the chosen installation')

def same_version_update(folder, env):
    own = folder / '_cyinstall/cyinstall.exe'
    before = receipt(folder)['install_dir']
    _, result = invoke([own, '--json', 'check'], env)
    check(result['current_version'] == result['latest_version'] == version, 'same application version is correctly reported up to date')
    _, result = invoke([own, '--json', 'update', '--apply'], env)
    check(result['status'] == 'up_to_date' and receipt(folder)['install_dir'] == before,
          'same-version update leaves the recorded installation path unchanged')
    invoke([own, '--json', 'verify'], env)

def uninstall(folder, env, originals, scope='user'):
    own = folder / '_cyinstall/cyinstall.exe'
    invoke([own,'--json','--scope',scope,'uninstall','--app','mrmybal.cywintask','--clean','--keep','config,data','--yes'], env)
    check(not (folder / 'CyWinTask.exe').exists(), 'engine uninstall removes only the managed program')
    preserved(originals)

setup = release / f'CyWinTask-{version}-win-x64-setup.exe'
try:
    sandbox, env, originals = environment('existing-and-default')
    canonical = sandbox / 'LocalAppData/Programs/CyWinTask'
    historical = sandbox / 'LocalAppData/Programs/CyWinTask-CyInstaller'
    invoke([previous/setup.name,'--silent'], env)
    check((historical / 'CyWinTask.exe').is_file(), 'previous real setup reproduces the historical suffixed installation')
    start_and_close(historical, env)
    invoke([setup,'--silent'], env, tuple(range(0,100)))
    check(Path(receipt(historical)['install_dir']).resolve() == historical and not (canonical / 'CyWinTask.exe').exists(),
          'corrected defaults do not relocate an existing managed installation')
    same_version_update(historical, env)
    integration(historical, sandbox, env)
    uninstall(historical, env, originals)
    canonical.mkdir(parents=True, exist_ok=True)
    sentinel = canonical / 'unknown-user-file.txt'; sentinel.write_text('must not be overwritten')
    code, _ = invoke([setup,'--silent'], env, tuple(range(1,100)))
    check(code != 0 and sentinel.read_text(encoding='utf-8') == 'must not be overwritten' and not (historical / 'CyWinTask.exe').exists(),
          'occupied canonical target is refused without overwrite or a fallback suffix')
    # Only remove our unregistered occupancy fixture; never an installed program.
    sentinel.unlink(); canonical.rmdir()
    invoke([setup,'--silent'], env)
    check(Path(receipt(canonical)['install_dir']).resolve() == canonical, 'fresh default uses the unchanged user parent and CyWinTask folder')
    integration(canonical, sandbox, env); start_and_close(canonical, env); same_version_update(canonical, env)
    preserved(originals); uninstall(canonical, env, originals)

    sandbox, env, originals = environment('custom')
    custom = work / 'destination personnalisée é' / 'Mon dossier'
    invoke([setup,'--silent','--dir',custom], env)
    check(Path(receipt(custom)['install_dir']).resolve() == custom, 'custom destination outside Program Files and with an arbitrary folder name is respected')
    integration(custom, sandbox, env); start_and_close(custom, env); same_version_update(custom, env)
    uninstall(custom, env, originals)

    sandbox, env, originals = environment('machine-default')
    machine = sandbox / 'ProgramFiles/CyWinTask'
    invoke([engine,'--json','--scope','machine','install','--manifest',release/'cyinstaller.json',
        '--payload',release/f'CyWinTask-{version}-win-x64.zip','--version',version], env)
    check(Path(receipt(machine)['install_dir']).resolve() == machine, 'machine default keeps Program Files as parent and CyWinTask as folder')
    integration(machine, sandbox, env, 'machine'); start_and_close(machine, env)
    uninstall(machine, env, originals, 'machine')
finally:
    for app in applications: close(app)
    for process in processes:
        if process.poll() is None:
            try: process.wait(timeout=15)
            except subprocess.TimeoutExpired: process.terminate(); process.wait()
    (work / 'results.json').write_text(json.dumps({'version':version,'passed':results},indent=2))
    print('Packaging acceptance artifacts: ' + str(work), flush=True)
