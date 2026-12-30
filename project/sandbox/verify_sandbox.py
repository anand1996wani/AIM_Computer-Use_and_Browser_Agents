"""Validate isolated VM/container permission policy for Module 3.

Checks the declarative sandbox policy without pretending to enforce kernel
isolation on the host OS. Use this alongside Docker/VM runtime flags.
"""
import argparse
import ipaddress
import json
from pathlib import Path
import sys

POLICY_PATH = Path(__file__).resolve().parent / "sandbox-policy.json"


def load_policy(path=POLICY_PATH):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def check_url_allowed(url, policy):
    from urllib.parse import urlparse

    parsed = urlparse(url)
    host = parsed.hostname or ""
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    if host in policy["network"]["block_metadata_endpoints"]:
        return False, f"metadata endpoint blocked: {host}"
    if host not in policy["network"]["allowed_hosts"]:
        return False, f"host not in allowlist: {host}"
    if port not in policy["network"]["allowed_ports"]:
        return False, f"port not in allowlist: {port}"
    try:
        ip = ipaddress.ip_address(host)
        if not ip.is_loopback and policy["network"]["default_action"] == "deny":
            return False, f"non-loopback address blocked: {host}"
    except ValueError:
        return False, f"non-literal host blocked under strict policy: {host}"
    return True, "allowed"


def validate_policy(policy):
    findings = []
    if not policy["user"].get("run_as_non_root"):
        findings.append("FAIL: container must run as non-root")
    if policy["user"].get("uid", 0) == 0:
        findings.append("FAIL: uid must not be 0")
    if not policy["filesystem"].get("root_readonly"):
        findings.append("FAIL: root filesystem must be read-only")
    if policy["network"].get("default_action") != "deny":
        findings.append("FAIL: network default_action must be deny")
    if "169.254.169.254" not in policy["network"].get("block_metadata_endpoints", []):
        findings.append("FAIL: cloud metadata endpoint must be blocked")
    if "ALL" not in policy["capabilities"].get("drop", []):
        findings.append("FAIL: capabilities.drop must include ALL")
    if not policy["capabilities"].get("no_new_privileges"):
        findings.append("FAIL: no_new_privileges must be true")
    if policy["limits"].get("memory_mb", 0) <= 0 or policy["limits"].get("pids_limit", 0) <= 0:
        findings.append("FAIL: resource limits must be positive")
    if policy["approval_gates"].get("default_decision") != "deny":
        findings.append("FAIL: approval_gates.default_decision must be deny")
    return findings


def docker_command(policy, image="computer-use-agent:latest", runs_dir="./runs"):
    net_flag = "--network=none" if not policy["network"]["allowed_hosts"] else "--network=bridge"
    return [
        "docker", "run", "--rm",
        f"--user={policy['user']['uid']}:{policy['user']['gid']}",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        f"--memory={policy['limits']['memory_mb']}m",
        f"--cpus={policy['limits']['cpus']}",
        f"--pids-limit={policy['limits']['pids_limit']}",
        net_flag,
        "-v", f"{runs_dir}:/runs:rw",
        "--tmpfs", "/tmp:rw,noexec,nosuid,size=128m",
        image,
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--policy", type=Path, default=POLICY_PATH)
    parser.add_argument("--check-url", action="append", default=[])
    parser.add_argument("--print-docker-cmd", action="store_true")
    args = parser.parse_args()

    policy = load_policy(args.policy)
    findings = validate_policy(policy)
    report = {
        "policy_valid": not findings,
        "findings": findings,
        "url_checks": {},
    }
    for url in args.check_url:
        allowed, reason = check_url_allowed(url, policy)
        report["url_checks"][url] = {"allowed": allowed, "reason": reason}
    if args.print_docker_cmd:
        report["docker_command"] = " ".join(docker_command(policy))
    print(json.dumps(report, indent=2))
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main())
