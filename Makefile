CC = gcc
CFLAGS = -Wall -Wextra -pthread

all: server client

# Compile server
server: server.c
	$(CC) $(CFLAGS) server.c -o server

# Compile client (used by Player 1, 2, and 3)
client: client.c
	$(CC) $(CFLAGS) client.c -o client

# Plays full games with three scripted clients
test: server
	python3 tests/play_test.py

clean:
	rm -f server client game.log scores.txt

.PHONY: all test clean
