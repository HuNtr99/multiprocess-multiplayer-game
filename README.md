# Concurrent Multiplayer Dots and Boxes

A Dots and Boxes game in C for three players. Each player connects to the server over TCP from their own terminal.

The project shows operating system concepts in practice: processes, threads, shared memory, locks, signals and sockets. It was a team project for the Operating Systems course at Multimedia University.

## How it works

| Part | Use in the game |
| :--- | :--- |
| `fork` | The server runs one child process per player |
| `shm_open` + `mmap` | All processes share one game state |
| Process-shared mutexes | Protect the game state, the log queue and the score file |
| Semaphore + logger thread | Game events are queued and written to `game.log` |
| Scheduler thread | Skips players who have left |
| Signals | `SIGCHLD` cleans up child processes. `SIGINT` saves the scores and stops the server |
| TCP sockets | Text messages between server and clients on port 8080 |

The server accepts all three players before it forks, because a child process only inherits the sockets that are already open.

## Requirements

- Linux, or Windows with WSL
- `gcc` and `make`
- Python 3, for the test only

On macOS the logger polls instead of using the semaphore, because macOS does not support unnamed semaphores. The game has been tested on Linux only.

## Run

```bash
make
./server
```

Then open three more terminals and run this in each one:

```bash
./client
```

The client connects to `127.0.0.1`, so all players use the same computer.

## Rules

```
    •─────•  2  •
    │     8     9
    •  3  •  4  •
   10    11    12
    •  5  •  6  •
```

- Type the number of a free line to draw it.
- Drawing the last side of a box wins the box.
- The turn always passes to the next player, also after winning a box.
- The player with the most boxes wins. A tie for the most boxes is a draw.
- Total wins are kept by player name in `scores.txt`.

## Test

```bash
make test
```

This starts the server and plays two full games with scripted clients. In the second game, one player leaves.

## Files

| File | Content |
| :--- | :--- |
| `server.c` | Server, game rules, shared memory, logging |
| `client.c` | Terminal client and board display |
| `tests/play_test.py` | End-to-end test |
