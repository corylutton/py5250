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
"""A Connection for the 5250 interaction"""

import logging
import select
import socket

# General Constants
BUFSIZE = 8192  # The largest are over 4K, this should cover all
TIMEOUT = 5

# 5250 GDS - The SNA record type of a 5250 data stream
GDS_EOR = 0xEF  # End of Record - it is preceeded by 0xFF

# Telnet Constants
TN_IAC = 0xFF  # Interpret As Command
TN_DO = 0xFD  # Command DO
TN_DONT = 0xFE  # Command DONT
TN_WONT = 0xFC  # Command WONT
TN_WILL = 0xFB  # Command WILL
TN_SE = 0xF0  # Subnegotiation End
TN_SB = 0xFA  # Subnegotiation Begin
TN_GA = 0xF9  # Go Ahead
TN_EL = 0xF8  # Erase Line
TN_EC = 0xF7  # Erase Character
TN_AYT = 0xF6  # Are You There
TN_AO = 0xF5  # Abort Output
TN_IP = 0xF4  # Interrupt Process
TN_BRK = 0xF3  # Break
TN_DM = 0xF2  # Data Mark
TN_NOP = 0xF1  # No Operation
TN_EOR_COMMAND = 0xEF  # IAC EOR command
TN_ABORT = 0xEE  # Abort
TN_SUSP = 0xED  # Suspend
TN_EOF = 0xEC  # End of File

# Telnet 5250 Negotiation Options
TN_EOR = 0x19  # End of Record
TN_NEW_ENV = 0x27  # New Environment
TN_TERM_TYPE = 0x18  # Terminal Type
TN_BINARY = 0x00  # Transmit Binary
TN_ECHO = 0x01  # Echo
TN_SUPPRESS_GO_AHEAD = 0x03  # Suppress Go Ahead

# Descriptive aliases matching the RFC option names
TN_NEW_ENVIRON = TN_NEW_ENV
TN_TERMINAL_TYPE = TN_TERM_TYPE
TN_TRANSMIT_BINARY = TN_BINARY
TN_END_OF_RECORD = TN_EOR
TN_EOR_OPTION = TN_EOR

TN_TERM_STRING = "IBM-3477-FC"  # Terminal String
TN_TERM_IS = 0x00  # Terminal Type IS
TN_TERM_SEND = 0x01  # Terminal Type SEND
TN_TERM_QUAL = TN_TERM_IS  # Backwards-compatible name

# New Environment subnegotiation codes (RFC 1572)
TN_NEW_ENV_IS = 0x00
TN_NEW_ENV_SEND = 0x01
TN_NEW_ENV_INFO = 0x02
TN_NEW_ENV_VAR = 0x00
TN_NEW_ENV_VALUE = 0x01
TN_NEW_ENV_ESC = 0x02
TN_NEW_ENV_USERVAR = 0x03

logger = logging.getLogger(__name__)


class Connection:
    """A connection to a telnet server negotiated into 5250 mode.

    This only handles the telnet portion of the protocol according to RFC 1205,
    it will not handle the 5250 specific portion.
    """

    def __init__(self, host, port):
        """Init"""
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.connect((host, port))
        self.sock.setblocking(False)

    def close(self):
        """Close the socket"""
        self.sock.close()

    def read(self):
        """Read 5250 data from the telnet server

        All 5250 data streams end with the GDS_EOR characters.  Once we get it
        we can return the 5250 data to the requestor for further processing.
        """
        data = b""
        while True:

            # Only recv if data waiting, prevents unbounded blocking
            ready = select.select([self.sock], [], [], TIMEOUT)
            if ready[0]:
                data += self.sock.recv(BUFSIZE)
            else:
                break

            # Telnet Negotiation Commands start with IAC,
            # they can have multiple commands, process them and reply
            # as a single packet if they come that way.
            if data[0] == TN_IAC:
                cmds = data.split(bytes([TN_IAC]))[1:]
                response = b""
                for c in cmds:
                    response += self._process_iac(c)

                if response:
                    self.write(response)

                logger.debug("IAC Data: %s", data)
                data = b""
                continue

            # 5250 Data has GDS_EOR endings
            if data[-1] == GDS_EOR:
                break

        return data

    def write(self, data):
        """Write 5250 data to the telnet server"""
        self.sock.send(data)

    def _process_iac(self, data):
        """Process IAC Data and return an approriate response"""
        cmd = data[0]
        opt = data[1] if len(data) > 1 else None

        # Handle the IAC commands and options
        response = b""
        if cmd == TN_DO:
            if opt in (TN_BINARY, TN_EOR, TN_TERM_TYPE):
                response = encode((TN_IAC, TN_WILL, opt))
            elif opt == TN_NEW_ENV:
                # Environment variables are not needed for 5250 mode.
                response = encode((TN_IAC, TN_WONT, opt))
            else:
                response = encode((TN_IAC, TN_WONT, opt))
        elif cmd == TN_WILL:
            if opt in (TN_BINARY, TN_EOR, TN_TERM_TYPE):
                response = encode((TN_IAC, TN_DO, opt))
            else:
                response = encode((TN_IAC, TN_DONT, opt))
        elif cmd == TN_WONT:
            response = encode((TN_IAC, TN_DONT, opt))
        # Handle sub options
        elif cmd == TN_SB:
            # Our Terminal Type Option
            if opt == TN_TERM_TYPE:
                response = encode(
                    (
                        TN_IAC,
                        TN_SB,
                        TN_TERM_TYPE,
                        TN_TERM_QUAL,
                        TN_TERM_STRING,
                        TN_IAC,
                        TN_SE,
                    )
                )

        return response


def encode(values):
    """Encode the values iterable as bytes"""
    encoded = b""
    for v in values:
        if isinstance(v, int):
            encoded += bytes([v])
        elif isinstance(v, bytes):
            encoded += v
        else:
            encoded += v.encode()

    return encoded
