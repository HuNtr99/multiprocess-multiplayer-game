"""End-to-end test: starts the server and plays full games with three clients.

Run from the repository root with `make test`.
"""
import os
import select
import shutil
import signal
import socket
import subprocess
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = ["ann", "bob", "cat"]


def play(order, quit_player=None):
    """Play one game. Returns (results, last board per player, scores.txt)."""
    work = tempfile.mkdtemp()
    server = subprocess.Popen([os.path.join(ROOT, "server")], cwd=work,
                              stdout=subprocess.DEVNULL, start_new_session=True)
    socks = []
    try:
        time.sleep(0.5)
        for name in NAMES:
            s = socket.create_connection(("127.0.0.1", 8080))
            s.sendall(f"NAME:{name}\n".encode())
            socks.append(s)
            time.sleep(0.1)

        moves = list(order)
        buffers, boards, results = [b""] * 3, [None] * 3, [None] * 3
        live = set(range(3))
        deadline = time.time() + 30
        while any(results[i] is None for i in live):
            assert time.time() < deadline, f"game stalled, {len(moves)} moves left"
            ready, _, _ = select.select([socks[i] for i in live], [], [], 0.5)
            for s in ready:
                i = socks.index(s)
                data = s.recv(4096)
                assert data, f"server closed the connection to player {i}"
                buffers[i] += data
                while b"\n" in buffers[i]:
                    raw, buffers[i] = buffers[i].split(b"\n", 1)
                    line = raw.decode()
                    if line.startswith("BOARD:"):
                        boards[i] = line
                    elif line.startswith(("WINNER:", "DRAW")):
                        results[i] = line
                    elif line == "PROMPT" and results[i] is None:
                        if i == quit_player:
                            s.close()
                            live.discard(i)
                            break
                        s.sendall(f"MOVE:{moves.pop(0)}\n".encode())
        time.sleep(0.3)
        path = os.path.join(work, "scores.txt")
        scores = open(path).read() if os.path.exists(path) else ""
        return [results[i] for i in sorted(live)], [boards[i] for i in sorted(live)], scores
    finally:
        for s in socks:
            s.close()
        # Stop the server and the child processes it forked
        os.killpg(server.pid, signal.SIGINT)
        server.wait(timeout=5)
        shutil.rmtree(work)
        time.sleep(0.5)


# Lines around each box: 1,3,7,8 | 2,4,8,9 | 3,5,10,11 | 4,6,11,12
results, boards, scores = play([1, 3, 7, 8, 2, 4, 9, 5, 10, 11, 6, 12])
# Players take turns A,B,C. Moves 4 (A), 7 (A), 10 (A) and 12 (C) close a box.
assert results == ["WINNER:ann"] * 3, results
assert boards == ["BOARD:111111111111AAAC:3,0,1"] * 3, boards
assert "ann:1\n" in scores, scores
print("PASS  full game, same result shown to all three players")

results, boards, scores = play([1, 3, 7, 8, 2, 4, 9, 5, 10, 11, 6, 12], quit_player=1)
assert len(results) == 2 and results[0] == results[1], results
print("PASS  game finishes when one player leaves")
