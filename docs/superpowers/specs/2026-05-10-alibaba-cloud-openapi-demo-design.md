# Alibaba Cloud OpenAPI Demo Design

## Goal

Create a small Python command-line project that verifies Alibaba Cloud OpenAPI credentials and lists ECS instances for a selected region.

## Architecture

The project uses Alibaba Cloud Python SDK V2 for ECS. Credentials are read from environment variables, a client is created for one region, and the script calls ECS `DescribeInstances` to prove the credentials work and show resource usage.

## Components

- `src/main.py` owns configuration loading, ECS client creation, API calling, and command-line output.
- `tests/test_main.py` covers environment validation and resource line formatting without calling Alibaba Cloud.
- `.env.example` documents the required environment variables.
- `README.md` explains setup, permissions, and usage.

## Error Handling

Missing credentials fail before any API call with a clear local error. Alibaba Cloud SDK errors are caught at the command-line boundary and printed with a non-zero exit code.

## Testing

Unit tests use Python `unittest` so the project can verify local behavior without installing test-only dependencies.
