"""Download the pinned official Windows engine; verify bytes before execution."""
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import urllib.error
import urllib.request
import zipfile

root = Path(__file__).resolve().parents[1]
pin = json.loads((root / 'packaging/CyInstaller-source.json').read_text())
destination = root / 'artifacts/tools/CyInstaller'
if all((destination / name).is_file() and hashlib.sha256((destination / name).read_bytes()).hexdigest() == digest
       for name, digest in pin['files'].items()):
    print('Pinned CyInstaller engine already verified.')
    raise SystemExit(0)

headers = {'User-Agent': 'CyWinTask-local-release', 'Accept': 'application/vnd.github+json'}
base = 'https://api.github.com/repos/' + pin['repository']
try:
    with urllib.request.urlopen(urllib.request.Request(base + '/releases/tags/' + pin['tag'], headers=headers), timeout=60) as response:
        release = json.load(response)
except urllib.error.HTTPError as error:
    if error.code not in (401, 404):
        raise
    # Git's existing credential helper is used only by this maintainer downloader.
    # No token is written to the project or shipped in the application.
    result = subprocess.run(['git', 'credential', 'fill'], input='protocol=https\nhost=github.com\n\n',
        text=True, capture_output=True, env=dict(os.environ, GIT_TERMINAL_PROMPT='0', GCM_INTERACTIVE='Never'), check=True)
    credential = dict(line.split('=', 1) for line in result.stdout.splitlines() if '=' in line)
    token = os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN') or credential.get('password')
    if not token:
        raise SystemExit('Authenticate Git with access to the CyInstaller repository before downloading.')
    headers['Authorization'] = 'Bearer ' + token
    with urllib.request.urlopen(urllib.request.Request(base + '/releases/tags/' + pin['tag'], headers=headers), timeout=60) as response:
        release = json.load(response)
asset = next(item for item in release['assets'] if item['name'] == pin['archive'])
headers['Accept'] = 'application/octet-stream'
with urllib.request.urlopen(urllib.request.Request(asset['url'], headers=headers), timeout=120) as response:
    archive = response.read()
if hashlib.sha256(archive).hexdigest() != pin['sha256']:
    raise SystemExit('CyInstaller archive SHA-256 mismatch; nothing was executed.')
with zipfile.ZipFile(io.BytesIO(archive)) as package:
    data = {name: package.read(name) for name in pin['files']}
for name, digest in pin['files'].items():
    if hashlib.sha256(data[name]).hexdigest() != digest:
        raise SystemExit('CyInstaller executable SHA-256 mismatch; nothing was executed.')
destination.mkdir(parents=True, exist_ok=True)
for name, content in data.items():
    (destination / name).write_bytes(content)
print('Official CyInstaller archive and both executables verified; engine ready.')
