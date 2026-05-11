import os
import unittest
from unittest.mock import patch

from src.main import (
    ConfigError,
    analyze_security_group_rules,
    format_instance,
    format_security_finding,
    load_settings,
)


class SettingsTests(unittest.TestCase):
    def test_load_settings_reads_required_environment_variables(self):
        env = {
            "ALIBABA_CLOUD_ACCESS_KEY_ID": "ak",
            "ALIBABA_CLOUD_ACCESS_KEY_SECRET": "secret",
            "ALIBABA_CLOUD_REGION_ID": "cn-hangzhou",
        }

        with patch.dict(os.environ, env, clear=True):
            settings = load_settings()

        self.assertEqual(settings.access_key_id, "ak")
        self.assertEqual(settings.access_key_secret, "secret")
        self.assertEqual(settings.region_id, "cn-hangzhou")

    def test_load_settings_reports_missing_credentials(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ConfigError) as raised:
                load_settings()

        self.assertIn("ALIBABA_CLOUD_ACCESS_KEY_ID", str(raised.exception))


class InstanceFormattingTests(unittest.TestCase):
    def test_format_instance_outputs_key_resource_fields(self):
        instance = {
            "InstanceId": "i-123",
            "InstanceName": "demo",
            "Status": "Running",
            "PublicIpAddress": {"IpAddress": ["1.2.3.4"]},
            "VpcAttributes": {"PrivateIpAddress": {"IpAddress": ["10.0.0.8"]}},
        }

        line = format_instance(instance)

        self.assertEqual(
            line,
            "i-123 | demo | Running | public=1.2.3.4 | private=10.0.0.8",
        )


class SecurityScanTests(unittest.TestCase):
    def test_public_ssh_ingress_is_high_risk(self):
        rules = [
            {
                "Direction": "ingress",
                "Policy": "Accept",
                "IpProtocol": "TCP",
                "PortRange": "22/22",
                "SourceCidrIp": "0.0.0.0/0",
            }
        ]

        findings = analyze_security_group_rules("sg-123", rules)

        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].severity, "HIGH")
        self.assertEqual(findings[0].reason, "SSH open to internet")
        self.assertEqual(
            format_security_finding(findings[0]),
            "HIGH | sg-123 | TCP | 22/22 | 0.0.0.0/0 | SSH open to internet",
        )

    def test_private_ingress_is_not_reported(self):
        rules = [
            {
                "Direction": "ingress",
                "Policy": "Accept",
                "IpProtocol": "TCP",
                "PortRange": "3306/3306",
                "SourceCidrIp": "10.0.0.0/8",
            }
        ]

        findings = analyze_security_group_rules("sg-123", rules)

        self.assertEqual(findings, [])


if __name__ == "__main__":
    unittest.main()
