# py5250lib

Library for 5250 communication

py5250lib is a minimal 5250 telnet handler meant for headless operation. This
accesses and IBM 5250 terminal server and performs functions that terminal
emulators do in order to communicate.

It provides the following:

- Telnet negotiation to switch to 5250 mode according to RFC 1205
- Reading from and writing to the screen.
- Tracking fields that can be used for entry.
- Process "AID" generating keys that cause the screen to update.

## Installing

Install and update using [pip](https://pip.pypa.io/en/stable/quickstart/):

```bash
$ pip install -U py5250lib
```

## Quickstart

```python
import py5250lib
from py5250lib.screen import AID_KEYS

# Create a screen
s = py5250lib.Screen("hostname", 23)

# Connect to the host
s.connect()

# Read the text of the screen
s.read()

# Read a section of text from the screen (row, col, length)
text = s.read(2, 10, 10)

# Write to the screen at a specific row/col position forcing a check
# of the available fields for error checking
s.write(2, 10, "Hello")

# Send one of the special "AID" keys, Note that this often causes the screen
# to change forcing a reload automatically, it also typically sends or
# clears all buffered field writes depending on the AID key.
s.send(AID_KEYS["ENTER"])

# Disconnet the screen
s.disconnect()
```

## Current Status

The library can connect and read the screen details, and provide basic
read/write functionality.
