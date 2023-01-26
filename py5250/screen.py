# Copyright 2023 Cory Lutton
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#  http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
""" A Screen for the 5250 interaction """
import dataclasses
import io
import logging
import struct

from .connection import Connection
from .field import Field

# Record Type
@dataclasses.dataclass
class GDS():
    lrl: int
    rec_type: int
    reserved: int
    var_len: int
    flags: int
    op_code: int

GDS_FORMAT = ">HHHBHB"

# 5250 AID Generating Keys
AID_KEYS = {
    "CLEAR": 0xBD,
    "ENTER": 0xF1,
    "HELP": 0xF3,
    "ROLL_UP": 0xF4,
    "ROLL_DOWN": 0xF5,
    "ROLL_LEFT": 0xD9,
    "ROLL_RIGHT": 0xDA,
    "PRINT": 0xF6,
    "F1": 0x31,
    "F2": 0x32,
    "F3": 0x33,
    "F4": 0x34,
    "F5": 0x35,
    "F6": 0x36,
    "F7": 0x37,
    "F8": 0x38,
    "F9": 0x39,
    "F10": 0x3A,
    "F11": 0x3B,
    "F12": 0x3C,
    "F13": 0xB1,
    "F14": 0xB2,
    "F15": 0xB3,
    "F16": 0xB4,
    "F17": 0xB5,
    "F18": 0xB6,
    "F19": 0xB7,
    "F20": 0xB8,
    "F21": 0xB9,
    "F22": 0xBA,
    "F23": 0xBB,
    "F24": 0xBC,
}

# 5250 Operation Codes
OP_NONE = 0x00
OP_INVITE = 0x01
OP_OUPUT = 0x02
OP_PUT_GET = 0x03
OP_SAVE = 0x04
OP_RESTORE = 0x05
OP_READ_IMMEDIATE = 0x06
OP_RESERVED1 = 0x07
OP_READ_SCREEN = 0x08
OP_RESERVED2 = 0x09
OP_CANCEL_INVITE = 0x0A
OP_MESSAGE_ON = 0x0B
OP_MESSAGE_OFF = 0x0C

# 5250 Commands
CMD_ESC = 0x04
CMD_CLEAR_FORMAT = 0x50
CMD_CLEAR_UNIT = 0x40
CMD_WRITE_DISPLAY = 0x11
CMD_READ_MDT = 0x52
CMD_SAVE_IMMED = 0x02
CMD_READ_IMMED = 0x72
CMD_READ_INPUT = 0x42
CMD_READ_MDT = 0x52
CMD_READ_SCREEN_IMMED = 0x62
CMD_ROLL = 0x23
CMD_WRITE_ERROR = 0x21
CMD_WRITE_STRUCTURED_FIELD = 0xF3

# 5250 Order Codes
OC_SET_BUFFER_ADDRESS = 0x11
OC_INSERT_CURSOR = 0x13
OC_MOVE_CURSOR = 0x14
OC_REPEAT_ADDRESS = 0x02
OC_ERASE_ADDRESS = 0x03
OC_START_HEADER = 0x01
OC_TRANSPARENT_DATA = 0x10
OC_WRITE_ATTRIBUTE = 0x12
OC_START_FIELD = 0x1D
OC_WRITE_DISPLAY_FIELD = 0x15
OC_CLEAR_ALTERNATE = 0x20

logger = logging.getLogger(__name__)


class Screen:
    """Represents a 5250 screen"""

    def __init__(self, host, port, auto_connect=False):
        """Init"""
        self.connection = None
        self.host = host
        self.port = port
        self.row = 24
        self.col = 80
        self.buffer = self._init_buffer()
        self.fields = []
        self.text_buf = []
        self.indicators = []

        if auto_connect:
            self.connect()

    def connect(self):
        """Connect to the host"""
        self.connection = Connection(self.host, self.port)
        self.buffer = self._init_buffer()
        self.fields = []
        self.text_buf = []
        self.indicators = []
        self._load()
        logger.info("Connected to: %s", self.host)

    def disconnect(self):
        """Disconnect from the host"""
        self.connection.close()
        self.buffer = self._init_buffer()
        self.fields = []
        self.text_buf = []
        self.indicators = []

    def read(self, row=None, col=None, length=None):
        """Read the whole screen or a part of it"""
        if not (row or col or length):
            buf = ""
            for r in self.buffer:
                for c in r:
                    buf += c if c else " "
                buf += "\n"

            return buf

        pos = row * self.col + col
        end = pos + length

        return self.buffer[pos:end]

    def send(self, aid_key):
        """Send an AID key"""
        pass

    def write(self, row, col, data):
        """Write to the screen

        Since the screen is a remote device, buffer the writes until
        a data element that causes a refresh event occurs (AID_KEY).

        When that occurs, we should send the packets to the server
        and check to ensure that everything is working as expected.
        """
        pos = row * self.col + col
        length = len(data)
        end = pos + length

        self.buffer = self.buffer[:pos] + data + self.buffer[end:]

    def _init_buffer(self):
        """Initialize the screen buffer"""
        return [["" for _ in range(self.col)] for _ in range(self.row)]

    def _encode_ebcdic(self, data):
        """Convert the ascii to ebcdic"""
        return data.encode("cp037")

    def _load(self):
        """Load the screen"""
        data = self.connection.read()
        logger.debug("Read %d", len(data))
        self._parse_5250(data)

    def _parse_5250(self, data):
        """Take a 5250 data stream and parse it to update the various
        fields and indicators of the screen.
        """
        # Strip GDS Header TODO: Do we really need this as named tuple?
        gds = GDS(*struct.unpack(GDS_FORMAT, data[:10]))

        # Detail of the 5250 protocol op code instructions
        detail = io.BufferedReader(io.BytesIO(data[10:]))

        # Handle OP Codes
        if gds.op_code == OP_NONE:
            pass
        elif gds.op_code == OP_INVITE:
            pass
        elif gds.op_code == OP_OUPUT:
            pass
        elif gds.op_code == OP_PUT_GET:
            self._parse_op_put(detail)
        elif gds.op_code == OP_SAVE:
            pass
        elif gds.op_code == OP_RESTORE:
            pass
        elif gds.op_code == OP_READ_IMMEDIATE:
            pass
        elif gds.op_code == OP_RESERVED1:
            pass
        elif gds.op_code == OP_READ_SCREEN:
            pass
        elif gds.op_code == OP_RESERVED2:
            pass
        elif gds.op_code == OP_CANCEL_INVITE:
            pass
        elif gds.op_code == OP_MESSAGE_ON:
            pass
        elif gds.op_code == OP_MESSAGE_OFF:
            pass
        else:
            logger.debug("Unknown OP: %s", gds.op_code)

        # Close our buffer
        detail.close()

    def _parse_op_put(self, data):
        """Parse a put/get operation.

        The data parameter should be an open bytes IO object so we can
        go through each byte of the operation easily.
        """
        # TODO: perhaps it is easier to just use an index into the
        # byte string?  If so then we can easily just pass a bytestring...
        # Perhaps a BufferedReader is better?  Peek/read?
        while True:
            c = data.read(1)

            # Exit if no more data before taking the byte
            if c == b"":
                break
            c = c[0]

            # Check for CMD Escapes
            if c == CMD_ESC:
                logger.debug("New Command")
                cmd = data.read(1)
                if cmd == b"":
                    break
                cmd = cmd[0]

                if cmd == CMD_WRITE_DISPLAY:
                    logger.debug("-Write to display")
                    _ = data.read(2)
                    oc = data.read(1)

                    # Process all the order commands in the
                    # write display block
                    while oc and not oc[0] == CMD_ESC:
                        oc = oc[0]
                        if oc == OC_START_HEADER:
                            logger.debug("--Start of header")
                            length = data.read(1)[0]
                            _ = data.read(length)
                        elif oc == OC_REPEAT_ADDRESS:
                            logger.debug("--Repeat to address")
                            row, col = self._parse_row_col(data)
                            text = self._parse_string(data)
                            self._write_screen(row, col, text)
                        elif oc == OC_INSERT_CURSOR:
                            logger.debug("--Insert cursor")
                        elif oc == OC_SET_BUFFER_ADDRESS:
                            self._parse_sba(data)
                        elif oc == OC_START_FIELD:
                            logger.debug("--Start of field")
                        elif oc == OC_CLEAR_ALTERNATE:
                            logger.debug("--Clear Alternate")
                            alt = data.read(1)[0]
                            if alt == 0x00:
                                self.row = 27
                                self.col = 132

                        # Check to make sure we are not hitting a new cmd
                        oc = data.peek(1)
                        if oc and oc[0] == CMD_ESC:
                            break

                        # Read the next
                        oc = data.read(1)
                elif cmd == CMD_CLEAR_UNIT:
                    logger.debug("-Clear Unit")
                    self.buffer = self._init_buffer()
                elif cmd == CMD_READ_MDT:
                    logger.debug("-Read MDT")
                    _ = data.read(2)  # Control Characters
                elif cmd == CMD_WRITE_STRUCTURED_FIELD:
                    logger.debug("-Write Structured Field")
                    self._write_query()
                    break

    def _parse_row_col(self, data):
        """Get the row, col information"""
        row = data.read(1)[0]
        col = data.read(1)[0]

        return row, col

    def _parse_sba(self, data):
        """Parse the set buffer address"""
        logger.debug("--Set Buffer Address")
        row, col = self._parse_row_col(data)

        # Here we find out if we have a field definition
        field = data.read(1)[0]

        if field == OC_START_FIELD:
            logger.debug("---Field")
            f1, f2, attrib, length = self._parse_start_field(data)
            # self.fields.append(Field(row, col, *sf))

        logger.debug("---RepeatedText %d", field)
        text = self._parse_string(data)
        self.text_buf.append((row, col, text))
        self._write_screen(row, col, text)

        if field == OC_START_FIELD:
            self.fields.append(Field(row, col, f1, f2, attrib, length, text))

    def _parse_start_field(self, data):
        """Parse a start field command"""
        format1 = data.read(1)[0]
        format2 = data.read(1)[0]
        attrib = data.read(1)[0]
        length = int.from_bytes(data.read(2), byteorder="big")

        return (format1, format2, attrib, length)

    def _parse_string(self, data):
        """Parse Get a string and convert to ASCII"""
        buf = b""
        c = data.peek(1)[0]
        while c and c > 0x1F:
            buf += data.read(1)
            c = data.peek(1)[0]

        if c:
            logger.debug("String parse: %d", c)

        if buf:
            logger.debug("Last char: %d", buf[-1])

        return buf.decode("cp037")

    def _write_screen(self, row, col, text):
        """Write the text into the screen buffer
        * Note that 5250 screens are 1 based and our buffer is 0 based
        """
        for t in text:
            self.buffer[row - 1][col - 1] = t
            col += 1

    def _write_query(self):
        """Reply back with the query response"""
        query_reply = (
            "\x9c\xdc\x71\x1b\x2f\x00\x08\x00\x27\xf9\xf0\xd9\x08\x00\x45\x00"
            "\x00\x87\x9c\x4c\x40\x00\x40\x06\x7e\x19\x0a\x09\x0a\xf9\x0a\x09"
            "\x01\x01\xc1\x32\x00\x17\x30\x44\x13\x72\x8c\xb8\xc4\x11\x80\x18"
            "\x00\xed\x20\x85\x00\x00\x01\x01\x08\x0a\x55\xb9\x6e\x25\x2b\x99"
            "\xb4\x20\x00\x51\x12\xa0\x00\x00\x04\x00\x80\x03\x00\x00\x88\x00"
            "\x44\xd9\x70\x80\x06\x00\x03\x02\x00\x00\x00\x00\x00\x00\x00\x00"
            "\x00\x00\x00\x00\x00\x00\x00\x00\x00\x01\xf3\xf1\xf7\xf9\xf0\xf0"
            "\xf2\x01\x01\x00\x00\x00\x70\x12\x01\xf4\x00\x00\x00\x7b\x31\x00"
            "\x00\x0f\xc8\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00"
            "\x00\x00\x00\xff\xef"
        )
        self.connection.write(query_reply)
        self._load()
