import logging

import py5250
from py5250.screen import AID_KEYS

logging.basicConfig(format='%(levelname)s:%(message)s', level=logging.DEBUG)

# Create a screen
s = py5250.Screen("pub400.com", 23)

# Connect to the host
s.connect()

# Read the text of the screen
print(s.read())

# Read a section of text from the screen (row, col, length)
# text = s.read(2, 10, 10)

# Write to the screen at a specific row/col position forcing a check
# of the available fields for error checking
# s.write(2, 10, "Hello")

# Send one of the special "AID" keys, Note that this often causes the screen
# to change forcing a reload automatically, it also typically sends or
# clears all buffered field writes depending on the AID key.
# s.send(AID_KEYS["ENTER"])

# Disconnet the screen
s.disconnect()
