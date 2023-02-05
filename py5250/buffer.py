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
""" A simple buffer that keeps track of position """


class BufReader:
    """Wrap a string and allow reading or peeking at next"""

    def __init__(self, buf) -> None:
        self._ibuf = 0
        self.buf = buf
        self._length = len(buf)

    def read(self, i: int = 1) -> bytes:
        """Read next number of bytes"""
        b = self.peek(i)

        self._ibuf += i
        return b

    def read_int(self, i: int = 1) -> int:
        """Read next number of bytes as int"""
        return int.from_bytes(self.read(i), "big")

    def peek(self, i: int) -> bytes:
        """Peek at next value"""
        if self._ibuf + i + 1 > len(self.buf):
            return b""

        return self.buf[self._ibuf : self._ibuf + i]

    def peek_int(self, i: int) -> int:
        """Peek at next bytes as int"""
        return int.from_bytes(self.peek(i), "big")
