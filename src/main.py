from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from typing import Any


class ConfigError(RuntimeError):
    """Raised when local Alibaba Cloud configuration is incomplete."""


@dataclass(frozen=True)
class Settings:
    access_key_id: str
    access_key_secret: str
    region_id: str
    page_size: int = 20


@dataclass(frozen=True)
class SecurityFinding:
    severity: str
    security_group_id: str
    protocol: str
    port_range: str
    source: str
    reason: str


HIGH_RISK_PORTS = {
    "22/22": "SSH open to internet",
    "3389/3389": "RDP open to internet",
    "3306/3306": "MySQL open to internet",
    "5432/5432": "PostgreSQL open to internet",
    "6379/6379": "Redis open to internet",
}


def load_settings() -> Settings:
    try:
        from dotenv import load_dotenv
    except ImportError:
        load_dotenv = None

    if load_dotenv is not None:
        load_dotenv()

    missing = [
        name
        for name in (
            "ALIBABA_CLOUD_ACCESS_KEY_ID",
            "ALIBABA_CLOUD_ACCESS_KEY_SECRET",
        )
        if not os.getenv(name)
    ]
    if missing:
        raise ConfigError(
            "Missing required environment variables: " + ", ".join(missing)
        )

    page_size_text = os.getenv("ALIBABA_CLOUD_PAGE_SIZE", "20")
    try:
        page_size = int(page_size_text)
    except ValueError as exc:
        raise ConfigError("ALIBABA_CLOUD_PAGE_SIZE must be an integer") from exc

    if page_size < 1 or page_size > 100:
        raise ConfigError("ALIBABA_CLOUD_PAGE_SIZE must be between 1 and 100")

    return Settings(
        access_key_id=os.environ["ALIBABA_CLOUD_ACCESS_KEY_ID"],
        access_key_secret=os.environ["ALIBABA_CLOUD_ACCESS_KEY_SECRET"],
        region_id=os.getenv("ALIBABA_CLOUD_REGION_ID", "cn-hangzhou"),
        page_size=page_size,
    )


def create_ecs_client(settings: Settings) -> Any:
    from alibabacloud_ecs20140526.client import Client as EcsClient
    from alibabacloud_tea_openapi import models as open_api_models

    config = open_api_models.Config(
        access_key_id=settings.access_key_id,
        access_key_secret=settings.access_key_secret,
    )
    config.endpoint = f"ecs.{settings.region_id}.aliyuncs.com"
    return EcsClient(config)


def describe_instances(client: Any, settings: Settings) -> list[dict[str, Any]]:
    from alibabacloud_ecs20140526 import models as ecs_models
    from alibabacloud_tea_util import models as util_models

    request = ecs_models.DescribeInstancesRequest(
        region_id=settings.region_id,
        page_size=settings.page_size,
    )
    response = client.describe_instances_with_options(
        request,
        util_models.RuntimeOptions(),
    )
    body = response.body.to_map()
    instances = body.get("Instances", {}).get("Instance", [])
    return instances or []


def describe_security_group_rules(
    client: Any,
    settings: Settings,
    security_group_id: str,
) -> list[dict[str, Any]]:
    from alibabacloud_ecs20140526 import models as ecs_models
    from alibabacloud_tea_util import models as util_models

    request = ecs_models.DescribeSecurityGroupAttributeRequest(
        region_id=settings.region_id,
        security_group_id=security_group_id,
        direction="ingress",
    )
    response = client.describe_security_group_attribute_with_options(
        request,
        util_models.RuntimeOptions(),
    )
    body = response.body.to_map()
    rules = body.get("Permissions", {}).get("Permission", [])
    return rules or []


def extract_security_group_ids(instances: list[dict[str, Any]]) -> list[str]:
    group_ids: set[str] = set()
    for instance in instances:
        groups = instance.get("SecurityGroupIds", {}).get("SecurityGroupId", [])
        for group_id in groups:
            group_ids.add(str(group_id))
    return sorted(group_ids)


def _first_ip(value: Any) -> str:
    if not isinstance(value, dict):
        return "-"
    addresses = value.get("IpAddress", [])
    if not addresses:
        return "-"
    return str(addresses[0])


def format_instance(instance: dict[str, Any]) -> str:
    instance_id = instance.get("InstanceId", "-")
    name = instance.get("InstanceName") or "-"
    status = instance.get("Status", "-")
    public_ip = _first_ip(instance.get("PublicIpAddress"))
    private_ip = _first_ip(
        instance.get("VpcAttributes", {}).get("PrivateIpAddress")
    )
    return (
        f"{instance_id} | {name} | {status} | "
        f"public={public_ip} | private={private_ip}"
    )


def _rule_source(rule: dict[str, Any]) -> str:
    return (
        rule.get("SourceCidrIp")
        or rule.get("Ipv6SourceCidrIp")
        or rule.get("SourcePrefixListId")
        or rule.get("SourceGroupId")
        or "-"
    )


def analyze_security_group_rules(
    security_group_id: str,
    rules: list[dict[str, Any]],
) -> list[SecurityFinding]:
    findings: list[SecurityFinding] = []
    for rule in rules:
        if str(rule.get("Direction", "")).lower() != "ingress":
            continue
        if str(rule.get("Policy", "")).lower() != "accept":
            continue

        source = _rule_source(rule)
        if source not in {"0.0.0.0/0", "::/0"}:
            continue

        protocol = str(rule.get("IpProtocol", "-"))
        port_range = str(rule.get("PortRange", "-"))
        reason = HIGH_RISK_PORTS.get(port_range)
        severity = "HIGH" if reason else "MEDIUM"
        if reason is None:
            reason = "Public ingress rule"

        findings.append(
            SecurityFinding(
                severity=severity,
                security_group_id=security_group_id,
                protocol=protocol,
                port_range=port_range,
                source=source,
                reason=reason,
            )
        )
    return findings


def format_security_finding(finding: SecurityFinding) -> str:
    return (
        f"{finding.severity} | {finding.security_group_id} | "
        f"{finding.protocol} | {finding.port_range} | "
        f"{finding.source} | {finding.reason}"
    )


def list_resources(client: Any, settings: Settings) -> int:
    instances = describe_instances(client, settings)
    print(f"Login OK. Region: {settings.region_id}")
    if not instances:
        print("No ECS instances found.")
        return 0

    print("InstanceId | Name | Status | Public IP | Private IP")
    for instance in instances:
        print(format_instance(instance))
    return 0


def scan_security(client: Any, settings: Settings) -> int:
    instances = describe_instances(client, settings)
    security_group_ids = extract_security_group_ids(instances)
    findings: list[SecurityFinding] = []
    for security_group_id in security_group_ids:
        rules = describe_security_group_rules(client, settings, security_group_id)
        findings.extend(analyze_security_group_rules(security_group_id, rules))

    print(f"Login OK. Region: {settings.region_id}")
    if not security_group_ids:
        print("No security groups found from ECS instances.")
        return 0
    if not findings:
        print("No risky public ingress rules found.")
        return 0

    print("Severity | SecurityGroupId | Protocol | PortRange | Source | Reason")
    for finding in findings:
        print(format_security_finding(finding))
    return 0


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    try:
        settings = load_settings()
        client = create_ecs_client(settings)
        if args == ["security"]:
            return scan_security(client, settings)
        if args:
            raise ConfigError("Usage: python -m src.main [security]")
        return list_resources(client, settings)
    except ConfigError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"Alibaba Cloud OpenAPI request failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
