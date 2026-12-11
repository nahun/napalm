from unittest import mock
import pytest
from textwrap import dedent


@pytest.mark.usefixtures("set_device_parameters")
class TestRCF(object):
    def test_rcf_basic(self):
        raw_config = dedent(
            """\
        hostname vEOS
        ip name-server 192.0.2.1
        !
        ip prefix-list PL-TEST-PREFIXES seq 10 permit 10.0.1.0/24 ge 32 le 32
        !
        router general
          control-functions
            code
              function TEST_FLOWSPEC_MATCH() {
                return flowspec.destination.prefix match prefix_list_v4 PL-TEST-PREFIXES;
              }
            EOF
        !
        management ssh
          idle-timeout 15
        !
        """
        )

        self.device.device.run_commands = mock.MagicMock()

        self.device._load_config(config=raw_config)

        expected_result = [
            "configure session {}".format(self.device.config_session),
            "rollback clean-config",
            "hostname vEOS",
            "ip name-server 192.0.2.1",
            "ip prefix-list PL-TEST-PREFIXES seq 10 permit 10.0.1.0/24 ge 32 le 32",
            "router general",
            "control-functions",
            {
                "cmd": "code",
                "input": "function TEST_FLOWSPEC_MATCH() {\nreturn flowspec.destination.prefix match prefix_list_v4 PL-TEST-PREFIXES;\n}\nEOF",
            },
            "management ssh",
            "idle-timeout 15",
            "end",
        ]

        self.device.device.run_commands.assert_called_with(expected_result, send_enable=True)

    def test_rcf_code_unit(self):
        raw_config = dedent(
            """\
        hostname vEOS
        ip name-server 192.0.2.1
        !
        ip prefix-list PL-TEST-PREFIXES seq 10 permit 10.0.1.0/24 ge 32 le 32
        !
        router general
          control-functions
            code unit FLOWSPEC_LIMIT
              function TEST_FLOWSPEC_MATCH() {
                return flowspec.destination.prefix match prefix_list_v4 PL-TEST-PREFIXES;
              }
            EOF
        !
        management ssh
          idle-timeout 15
        !
        """
        )

        self.device.device.run_commands = mock.MagicMock()

        self.device._load_config(config=raw_config)

        expected_result = [
            "configure session {}".format(self.device.config_session),
            "rollback clean-config",
            "hostname vEOS",
            "ip name-server 192.0.2.1",
            "ip prefix-list PL-TEST-PREFIXES seq 10 permit 10.0.1.0/24 ge 32 le 32",
            "router general",
            "control-functions",
            {
                "cmd": "code unit FLOWSPEC_LIMIT",
                "input": "function TEST_FLOWSPEC_MATCH() {\nreturn flowspec.destination.prefix match prefix_list_v4 PL-TEST-PREFIXES;\n}\nEOF",
            },
            "management ssh",
            "idle-timeout 15",
            "end",
        ]

        self.device.device.run_commands.assert_called_with(expected_result, send_enable=True)

    def test_rcf_multiple_code_units(self):
        raw_config = dedent(
            """\
        hostname vEOS
        ip name-server 192.0.2.1
        !
        ip prefix-list PL-TEST1-PREFIXES seq 10 permit 10.0.1.0/24 ge 32 le 32
        ip prefix-list PL-TEST2-PREFIXES seq 10 permit 192.168.1.0/24 ge 32 le 32
        !
        router general
          control-functions
            code
              function TEST_CODE_ONE() {
                return flowspec.destination.prefix match prefix_list_v4 PL-TEST1-PREFIXES;
              }
            EOF
            code unit TEST_UNIT_TWO
              function TEST_CODE_TWO() {
                return flowspec.destination.prefix match prefix_list_v4 PL-TEST2-PREFIXES;
              }
            EOF
        !
        management ssh
          idle-timeout 15
        !
        """
        )

        self.device.device.run_commands = mock.MagicMock()

        self.device._load_config(config=raw_config)

        expected_result = [
            "configure session {}".format(self.device.config_session),
            "rollback clean-config",
            "hostname vEOS",
            "ip name-server 192.0.2.1",
            "ip prefix-list PL-TEST1-PREFIXES seq 10 permit 10.0.1.0/24 ge 32 le 32",
            "ip prefix-list PL-TEST2-PREFIXES seq 10 permit 192.168.1.0/24 ge 32 le 32",
            "router general",
            "control-functions",
            {
                "cmd": "code",
                "input": "function TEST_CODE_ONE() {\nreturn flowspec.destination.prefix match prefix_list_v4 PL-TEST1-PREFIXES;\n}\nEOF",
            },
            {
                "cmd": "code unit TEST_UNIT_TWO",
                "input": "function TEST_CODE_TWO() {\nreturn flowspec.destination.prefix match prefix_list_v4 PL-TEST2-PREFIXES;\n}\nEOF",
            },
            "management ssh",
            "idle-timeout 15",
            "end",
        ]

        self.device.device.run_commands.assert_called_with(expected_result, send_enable=True)
