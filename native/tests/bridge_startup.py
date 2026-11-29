"""Check the real collector's basic startup and optional GPU warmup independently."""
import argparse
import math
import os
from pathlib import Path
import queue
import struct
import subprocess
import threading
import time

parser = argparse.ArgumentParser()
parser.add_argument('--require-gpu', action='store_true')
parser.add_argument('--performance', action='store_true')
args = parser.parse_args()
root = Path(__file__).resolve().parents[2]
collector = Path(os.environ.get('CYWINTASK_TEST_DIST', root / 'dist-native')) / 'bridge/CyWinTask.Bridge.exe'
started = time.monotonic()
process = subprocess.Popen([str(collector), str(os.getpid())], stdin=subprocess.PIPE,
    stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
frames = queue.Queue()
if args.performance:
    process.stdin.write(b'M 1\n')
    process.stdin.flush()

def read_frames():
    try:
        while True:
            header = process.stdout.read(4)
            if len(header) != 4:
                raise EOFError('Collector stopped before completing the check')
            length, = struct.unpack('<I', header)
            assert 0 < length <= 16 * 1024 * 1024
            body = process.stdout.read(length)
            assert len(body) == length
            frames.put(body)
    except BaseException as error:
        frames.put(error)

threading.Thread(target=read_frames, daemon=True).start()
try:
    first = True
    deadline = started + 60
    while time.monotonic() < deadline:
        body = frames.get(timeout=max(0.1, deadline - time.monotonic()))
        if isinstance(body, BaseException): raise body
        if body[0] != 1: continue
        count, = struct.unpack_from('<i', body, 41)
        assert count > 0
        if first:
            elapsed = time.monotonic() - started
            assert elapsed < 20, f'Basic snapshot blocked for {elapsed:.1f}s'
            print(f'PASS real basic snapshot in {elapsed:.2f}s ({count} processes)', flush=True)
            first = False
        offset, valid_gpu = 45, False
        for _ in range(count):
            row = struct.unpack_from('<iqi6dqiiB', body, offset)
            valid_gpu |= math.isfinite(row[4])
            offset += struct.calcsize('<iqi6dqiiB')
            for _ in range(2):
                size, = struct.unpack_from('<i', body, offset)
                assert 0 <= size <= len(body) - offset - 4
                offset += 4 + size
        if valid_gpu:
            print('PASS real GPU process counters become available after warmup', flush=True)
            break
    else:
        assert not args.require_gpu, 'GPU process counters did not become available'
        print('GPU counters unavailable on this machine', flush=True)
finally:
    try:
        process.stdin.write(b'Q\n'); process.stdin.flush()
        process.wait(timeout=3)
    except (OSError, subprocess.TimeoutExpired):
        process.kill(); process.wait()
