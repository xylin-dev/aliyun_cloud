# Security Group Scan Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a `security` CLI command that reports risky public ingress rules in ECS security groups.

**Architecture:** Reuse the existing settings and ECS client. Add pure functions for extracting security group IDs, detecting public ingress risks, and formatting findings. Add cloud-call helpers that fetch security group attributes through ECS `DescribeSecurityGroupAttribute`.

**Tech Stack:** Python 3.9+, Alibaba Cloud ECS SDK V2, Python standard-library `unittest`.

---

### Task 1: Security Rule Tests

**Files:**
- Modify: `tests/test_main.py`

- [x] **Step 1: Write failing tests**

Add tests that expect public SSH ingress to produce a `HIGH` finding and private CIDR ingress to produce no finding.

- [x] **Step 2: Run tests to verify failure**

Run: `python -m unittest discover -s tests -v`
Expected: fail because security scan functions do not exist yet.

### Task 2: Security Rule Implementation

**Files:**
- Modify: `src/main.py`

- [x] **Step 1: Add security finding model**

Add a `SecurityFinding` dataclass with `severity`, `security_group_id`, `protocol`, `port_range`, `source`, and `reason`.

- [x] **Step 2: Add risk detection functions**

Add `analyze_security_group_rules` and `format_security_finding`.

- [x] **Step 3: Run tests**

Run: `python -m unittest discover -s tests -v`
Expected: all tests pass.

### Task 3: Cloud Integration and CLI

**Files:**
- Modify: `src/main.py`
- Modify: `README.md`

- [x] **Step 1: Fetch security group details**

Add helpers for extracting security group IDs from instances and calling `describe_security_group_attribute_with_options`.

- [x] **Step 2: Add `security` command routing**

Keep `python -m src.main` as the default resource list and add `python -m src.main security` for security scan output.

- [x] **Step 3: Document usage**

Add the security scan command and expected output to `README.md`.

- [x] **Step 4: Final verification**

Run: `python -m unittest discover -s tests -v`
Expected: all tests pass.
