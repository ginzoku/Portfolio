import subprocess
import sys

def main():
    out = subprocess.check_output(['netstat', '-ano'], text=True, encoding='utf-8', errors='ignore')
    lines = [l for l in out.splitlines() if ':8000' in l]
    if not lines:
        print('No listener found on port 8000')
        return
    pids = set()
    for l in lines:
        parts = l.split()
        if parts:
            pid = parts[-1]
            pids.add(pid)
    for pid in pids:
        print('Found PID', pid)
        try:
            proc = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/FO', 'LIST'], text=True, capture_output=True)
            print(proc.stdout)
        except Exception as e:
            print('tasklist error:', e)
        try:
            subprocess.run(['taskkill', '/PID', pid, '/F'], check=True)
            print('Killed', pid)
        except subprocess.CalledProcessError as e:
            print('Failed to kill', pid, e)

if __name__ == '__main__':
    main()
