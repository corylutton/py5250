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
""" A Connection for the 5250 interaction """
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

# Telnet 5250 Negotiation Options
TN_NEW_ENV = 0x27  # New Environment
TN_TERM_TYPE = 0x18  # Terminal Type
TN_TERM_STRING = "IBM-3477-FC"  # Terminal String
TN_TERM_QUAL = 0x00  # Terminal Qualifier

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
            if opt == TN_NEW_ENV:
                # We can probably avoid doing environment
                response = encode((TN_IAC, TN_WONT, opt))
            else:
                response = encode((TN_IAC, TN_WILL, opt))
        elif cmd == TN_WILL:
            response = encode((TN_IAC, TN_DO, opt))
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
