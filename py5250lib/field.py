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
""" A Field for the 5250 interaction """


class Field:
    """A field on the screen"""

    def __init__(self, row, col, format1, format2, attrib, length, value):
        """Init"""
        self.row = row
        self.col = col
        self.format1 = format1
        self.format2 = format2
        self.attrib = attrib
        self.length = length
        self.value = value

    def __str__(self):
        """String"""
        return "Field-R/C-{}:{}-Len-{}-Val-{}".format(
            self.row, self.col, self.length, self.value
        )

    def __repr__(self):
        """Repr"""
        return self.__str__()
