import unittest

from py5250 import connection


class TestTelnetConstants(unittest.TestCase):
    def test_5250_required_options(self):
        self.assertEqual(connection.TN_TRANSMIT_BINARY, 0)
        self.assertEqual(connection.TN_TERMINAL_TYPE, 24)
        self.assertEqual(connection.TN_EOR, 25)

    def test_rfc854_command_codes(self):
        self.assertEqual(connection.TN_NOP, 241)
        self.assertEqual(connection.TN_GA, 249)
        self.assertEqual(connection.TN_SB, 250)
        self.assertEqual(connection.TN_IAC, 255)

    def test_accepts_required_option_negotiation(self):
        telnet = connection.Connection.__new__(connection.Connection)
        self.assertEqual(
            telnet._process_iac(bytes((connection.TN_DO, connection.TN_BINARY))),
            bytes((connection.TN_IAC, connection.TN_WILL, connection.TN_BINARY)),
        )
        self.assertEqual(
            telnet._process_iac(bytes((connection.TN_WILL, connection.TN_EOR))),
            bytes((connection.TN_IAC, connection.TN_DO, connection.TN_EOR)),
        )

    def test_rejects_new_environment_option(self):
        telnet = connection.Connection.__new__(connection.Connection)
        self.assertEqual(
            telnet._process_iac(bytes((connection.TN_DO, connection.TN_NEW_ENV))),
            bytes((connection.TN_IAC, connection.TN_WONT, connection.TN_NEW_ENV)),
        )


if __name__ == "__main__":
    unittest.main()
