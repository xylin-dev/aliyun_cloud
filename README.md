# Alibaba Cloud OpenAPI Python Demo

A small Python CLI for Alibaba Cloud OpenAPI. It validates AccessKey credentials,
lists ECS instances, and can scan ECS security groups for risky public ingress
rules.

## Requirements

- Python 3.9+
- A RAM user AccessKey
- ECS read-only permission, such as `AliyunECSReadOnlyAccess`

Do not use a root account AccessKey. Do not commit real credentials.

## Install

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Configure

Copy `.env.example` to `.env`, then fill in your Alibaba Cloud credentials:

```powershell
Copy-Item .env.example .env
```

Required variables:

- `ALIBABA_CLOUD_ACCESS_KEY_ID`
- `ALIBABA_CLOUD_ACCESS_KEY_SECRET`
- `ALIBABA_CLOUD_REGION_ID`, for example `cn-hangzhou`
- `ALIBABA_CLOUD_PAGE_SIZE`, default `20`

## List ECS Resources

```powershell
python -m src.main
```

Successful output starts with:

```text
Login OK. Region: cn-hangzhou
InstanceId | Name | Status | Public IP | Private IP
...
```

If no ECS instances exist in the region, the command prints
`No ECS instances found.`. That still means credentials and OpenAPI access worked.

## Scan Security Groups

```powershell
python -m src.main security
```

The scan checks ECS security groups attached to your instances. It reports
accepted ingress rules open to `0.0.0.0/0` or `::/0`.

High-risk ports:

- `22/22` SSH
- `3389/3389` RDP
- `3306/3306` MySQL
- `5432/5432` PostgreSQL
- `6379/6379` Redis

Example finding:

```text
HIGH | sg-xxx | TCP | 22/22 | 0.0.0.0/0 | SSH open to internet
```

If no risky rules are found, the command prints
`No risky public ingress rules found.`

## Test

```powershell
python -m unittest discover -s tests -v
```
