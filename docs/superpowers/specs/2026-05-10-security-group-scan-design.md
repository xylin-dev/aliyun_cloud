# Security Group Scan Design

## Goal

Extend the Alibaba Cloud OpenAPI demo with a `security` command that finds risky ECS security group ingress rules.

## Architecture

The existing ECS client and settings remain shared. The default command still lists ECS instances. The new `security` command lists ECS instances, gathers their security group IDs, calls ECS `DescribeSecurityGroupAttribute`, and evaluates ingress rules locally.

## Risk Rules

The first version flags accepted ingress rules from public sources:

- `0.0.0.0/0`
- `::/0`

It marks SSH `22/22`, RDP `3389/3389`, MySQL `3306/3306`, PostgreSQL `5432/5432`, and Redis `6379/6379` as `HIGH`. Other public ingress rules are `MEDIUM`.

## Output

If risks are found, the CLI prints one row per finding:

`HIGH | sg-xxx | tcp | 22/22 | 0.0.0.0/0 | SSH open to internet`

If no risks are found, it prints `No risky public ingress rules found.`

## Testing

Unit tests cover risk detection and output formatting using plain dictionaries. They do not call Alibaba Cloud.
