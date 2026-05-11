# Alibaba Cloud OpenAPI Demo Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a small Python CLI that validates Alibaba Cloud OpenAPI credentials and lists ECS instances.

**Architecture:** Read AccessKey credentials from environment variables, create an Alibaba Cloud ECS SDK V2 client for the configured region, call `DescribeInstances`, and print concise resource rows. Keep local tests independent from cloud access.

**Tech Stack:** Python 3.9+, Alibaba Cloud ECS SDK V2, Python standard-library `unittest`.

---

### Task 1: Local Behavior Tests

**Files:**
- Create: `tests/test_main.py`

- [x] **Step 1: Write failing tests**

Add tests for environment loading, missing credential errors, and instance formatting.

- [x] **Step 2: Run tests to verify failure**

Run: `python -m unittest discover -s tests -v`
Expected: fail because `src.main` does not exist yet.

### Task 2: CLI Implementation

**Files:**
- Create: `src/main.py`
- Create: `src/__init__.py`

- [x] **Step 1: Implement settings and formatting**

Create `Settings`, `ConfigError`, `load_settings`, and `format_instance`.

- [x] **Step 2: Implement ECS API call**

Create an ECS client with `alibabacloud_tea_openapi.models.Config`, call `describe_instances_with_options`, and normalize `response.body.to_map()`.

- [x] **Step 3: Run tests**

Run: `python -m unittest discover -v`
Expected: all tests pass.

### Task 3: Project Documentation

**Files:**
- Create: `requirements.txt`
- Create: `.env.example`
- Create: `README.md`

- [x] **Step 1: Add dependencies**

List Alibaba Cloud SDK packages required by `src/main.py`.

- [x] **Step 2: Document setup and usage**

Explain RAM permissions, environment variables, dependency installation, and `python -m src.main`.

- [x] **Step 3: Final verification**

Run: `python -m unittest discover -v`
Expected: all tests pass.
