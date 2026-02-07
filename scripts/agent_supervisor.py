#!/usr/bin/env python3
"""Outer-loop supervisor for autonomous multi-session agent execution.

Supports multiple coding backends (Codex or Claude Code) per run.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import os
import subprocess
import sys
import time
import signal
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List


@dataclass
class PackageEntry:
    id: str
    title: str
    status: str
    deps: List[str]
    file: Path
    status_line_idx: int


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def parse_inline_list(value: str) -> List[str]:
    value = value.strip()
    if value == "[]":
        return []
    m = re.match(r"^\[(.*)\]$", value)
    if not m:
        return []
    inner = m.group(1).strip()
    if not inner:
        return []
    return [item.strip().strip("'\"") for item in inner.split(",") if item.strip()]


def parse_backlog(backlog_path: Path) -> tuple[List[str], List[PackageEntry]]:
    lines = read_text(backlog_path).splitlines(keepends=True)

    in_packages = False
    packages: List[PackageEntry] = []
    current: Dict[str, object] | None = None

    for idx, line in enumerate(lines):
        if line.startswith("packages:"):
            in_packages = True
            continue

        if not in_packages:
            continue

        m_id = re.match(r"^\s{2}- id:\s*(\S+)\s*$", line)
        if m_id:
            if current is not None:
                packages.append(
                    PackageEntry(
                        id=str(current.get("id", "")),
                        title=str(current.get("title", "")),
                        status=str(current.get("status", "")),
                        deps=list(current.get("deps", [])),
                        file=Path(str(current.get("file", ""))),
                        status_line_idx=int(current.get("status_line_idx", -1)),
                    )
                )
            current = {"id": m_id.group(1), "deps": []}
            continue

        if current is None:
            continue

        m_key = re.match(r"^\s{4}(\w+):\s*(.*)$", line)
        if not m_key:
            if re.match(r"^\S", line):
                break
            continue

        key = m_key.group(1)
        value = m_key.group(2).strip()

        if key == "deps":
            current["deps"] = parse_inline_list(value)
        elif key == "status":
            current["status"] = value
            current["status_line_idx"] = idx
        elif key == "file":
            current["file"] = value
        elif key == "title":
            current["title"] = value

    if current is not None:
        packages.append(
            PackageEntry(
                id=str(current.get("id", "")),
                title=str(current.get("title", "")),
                status=str(current.get("status", "")),
                deps=list(current.get("deps", [])),
                file=Path(str(current.get("file", ""))),
                status_line_idx=int(current.get("status_line_idx", -1)),
            )
        )

    valid = [p for p in packages if p.id and p.status and p.status_line_idx >= 0]
    return lines, valid


def update_backlog_status(lines: List[str], package: PackageEntry, new_status: str) -> List[str]:
    old_line = lines[package.status_line_idx]
    lines[package.status_line_idx] = re.sub(r"status:\s*\S+", f"status: {new_status}", old_line)
    return lines


def load_state(state_path: Path) -> Dict[str, object]:
    if not state_path.exists():
        return {"attempts": {}, "runs": []}
    try:
        return json.loads(read_text(state_path))
    except json.JSONDecodeError:
        return {"attempts": {}, "runs": []}


def save_state(state_path: Path, state: Dict[str, object]) -> None:
    write_text(state_path, json.dumps(state, indent=2, sort_keys=True) + "\n")


def find_latest_session_file(sessions_dir: Path) -> Path | None:
    if not sessions_dir.exists():
        return None
    candidates = sorted([p for p in sessions_dir.glob("*.md") if p.is_file()])
    if not candidates:
        return None
    return candidates[-1]


def choose_next_package(packages: List[PackageEntry]) -> PackageEntry | None:
    done_ids = {p.id for p in packages if p.status == "done"}
    for pkg in packages:
        if pkg.status not in {"todo", "in_progress"}:
            continue
        if all(dep in done_ids for dep in pkg.deps):
            return pkg
    return None


def build_prompt(repo_root: Path, pkg: PackageEntry, latest_session: Path | None) -> str:
    session_ref = str(latest_session) if latest_session else "(none found)"
    today = dt.date.today().isoformat()
    return f"""
You are executing one work package in this repository.

Read these files first:
- {repo_root / 'AGENTS.md'}
- {repo_root / 'control/backlog.yaml'}
- {pkg.file}
- {session_ref}

Execution target:
- Package ID: {pkg.id}
- Package title: {pkg.title}

Hard constraints:
1. Work only on this package.
2. Respect allowed paths in the package file.
3. If you critique or block, include evidence and a better alternative.
4. Run deterministic checks listed in the package file.

Required updates before finishing:
1. Update package metadata status in {pkg.file}.
2. Update status for {pkg.id} in {repo_root / 'control/backlog.yaml'}.
3. Update or append today's session note in {repo_root / f'control/sessions/{today}.md'}.

If completed, mark as done and state exactly what was validated.
If not completed, keep status as in_progress or blocked and provide concrete blocker evidence.

Final response must be concise JSON object with keys:
- package_id
- outcome
- checks_run
- changed_files
- next_step
""".strip()


def run_codex_once(
    repo_root: Path,
    run_dir: Path,
    prompt: str,
    model: str | None,
    sandbox: str,
) -> int:
    cmd = [
        "codex",
        "exec",
        "--cd",
        str(repo_root),
        "--sandbox",
        sandbox,
        "--full-auto",
        "--json",
        "--output-last-message",
        str(run_dir / "last_message.txt"),
        "-",
    ]

    if model:
        cmd.extend(["--model", model])

    proc = subprocess.run(
        cmd,
        input=prompt,
        text=True,
        capture_output=True,
        check=False,
    )

    write_text(run_dir / "prompt.txt", prompt + "\n")
    write_text(run_dir / "stdout.jsonl", proc.stdout)
    write_text(run_dir / "stderr.log", proc.stderr)
    metadata = {
        "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
        "cmd": cmd,
        "exit_code": proc.returncode,
        "backend": "codex",
    }
    write_text(run_dir / "meta.json", json.dumps(metadata, indent=2) + "\n")
    return proc.returncode


def run_claude_once(
    repo_root: Path,
    run_dir: Path,
    prompt: str,
    model: str | None,
) -> int:
    # Assumes the Anthropic Claude Code CLI is installed as `claude`.
    claude_home = repo_root / ".claude"
    claude_home.mkdir(parents=True, exist_ok=True)
    cmd = [
        "claude",
        "-p",
        "--dangerously-skip-permissions",
        "--permission-mode",
        "bypassPermissions",
        prompt,
    ]
    if model:
        cmd.extend(["--model", model])

    env = os.environ.copy()
    env["CLAUDE_HOME"] = str(claude_home)

    proc = subprocess.run(
        cmd,
        cwd=str(repo_root),
        text=True,
        capture_output=True,
        check=False,
        env=env,
    )

    write_text(run_dir / "prompt.txt", prompt + "\n")
    write_text(run_dir / "stdout.txt", proc.stdout)
    write_text(run_dir / "stderr.log", proc.stderr)
    metadata = {
        "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
        "cmd": cmd,
        "exit_code": proc.returncode,
        "backend": "claude",
    }
    write_text(run_dir / "meta.json", json.dumps(metadata, indent=2) + "\n")
    return proc.returncode


def mark_blocked_if_exceeded(
    backlog_path: Path,
    lines: List[str],
    pkg: PackageEntry,
    attempts: int,
    max_attempts_per_package: int,
) -> bool:
    if attempts < max_attempts_per_package:
        return False
    new_lines = update_backlog_status(lines, pkg, "blocked")
    write_text(backlog_path, "".join(new_lines))
    return True


def parse_duration_seconds(duration_str: str) -> int:
    """Parse duration like 2h, 30m, 1h30m, 90s to seconds."""
    cleaned = re.sub(r"\s+", "", duration_str or "")
    if not cleaned:
        raise ValueError("empty duration")

    total = 0
    remainder = cleaned
    for pattern, multiplier in [(r"(\d+)[hH]", 3600), (r"(\d+)[mM]", 60), (r"(\d+)[sS]", 1)]:
        match = re.search(pattern, remainder)
        if match:
            total += int(match.group(1)) * multiplier
            remainder = re.sub(pattern, "", remainder, count=1)

    if remainder:
        raise ValueError(f"invalid duration: {duration_str}")
    if total <= 0:
        raise ValueError(f"invalid duration: {duration_str}")
    return total


class StopFlags:
    def __init__(self) -> None:
        self.stop_requested = False

    def request_stop(self, *_args: object) -> None:
        self.stop_requested = True


def should_stop(stop_flags: StopFlags, stop_file: Path | None) -> bool:
    if stop_flags.stop_requested:
        return True
    if stop_file and stop_file.exists():
        return True
    return False


def wait_if_paused(
    stop_flags: StopFlags,
    pause_file: Path | None,
    stop_file: Path | None,
    check_interval: float,
) -> bool:
    if not pause_file:
        return False
    if not pause_file.exists():
        return False
    print(f"Paused: {pause_file} exists. Remove it to resume.")
    while pause_file.exists():
        if should_stop(stop_flags, stop_file):
            return True
        time.sleep(check_interval)
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Agent outer-loop supervisor")
    parser.add_argument("--repo", default=".", help="Repository root")
    parser.add_argument("--backlog", default="control/backlog.yaml", help="Backlog YAML path")
    parser.add_argument("--sessions-dir", default="control/sessions", help="Session notes directory")
    parser.add_argument("--state", default="control/loop/state.json", help="Supervisor state file")
    parser.add_argument("--runs-dir", default="control/loop/runs", help="Per-run logs directory")
    parser.add_argument("--max-iterations", type=int, default=20, help="Maximum agent invocations")
    parser.add_argument(
        "--max-duration",
        default=None,
        help='Maximum wall-clock duration (e.g. "2h", "30m", "1h30m", "90s")',
    )
    parser.add_argument("--max-attempts-per-package", type=int, default=5, help="Retry cap per package")
    parser.add_argument("--backend", default="codex", choices=["codex", "claude"], help="Agent backend")
    parser.add_argument("--model", default=None, help="Backend model override")
    parser.add_argument(
        "--sandbox",
        default="workspace-write",
        choices=["read-only", "workspace-write", "danger-full-access"],
        help="Codex sandbox mode",
    )
    parser.add_argument("--dry-run", action="store_true", help="Select next package only")
    parser.add_argument(
        "--pause-file",
        default="control/loop/PAUSE",
        help="Path to pause file. While present, supervisor waits.",
    )
    parser.add_argument(
        "--stop-file",
        default="control/loop/STOP",
        help="Path to stop file. When present, supervisor exits after current loop.",
    )
    parser.add_argument(
        "--pause-check-seconds",
        type=float,
        default=2.0,
        help="Seconds between pause/stop checks while waiting.",
    )
    parser.add_argument(
        "--test-prompt",
        default=None,
        help="Override package/backlog flow and run this prompt repeatedly",
    )
    parser.add_argument(
        "--test-iterations",
        type=int,
        default=1,
        help="Iterations to run with --test-prompt (default: 1)",
    )
    args = parser.parse_args()

    repo_root = Path(args.repo).resolve()
    backlog_path = (repo_root / args.backlog).resolve()
    sessions_dir = (repo_root / args.sessions_dir).resolve()
    state_path = (repo_root / args.state).resolve()
    runs_dir = (repo_root / args.runs_dir).resolve()
    pause_file = (repo_root / args.pause_file).resolve() if args.pause_file else None
    stop_file = (repo_root / args.stop_file).resolve() if args.stop_file else None

    runs_dir.mkdir(parents=True, exist_ok=True)
    state_path.parent.mkdir(parents=True, exist_ok=True)
    if pause_file:
        pause_file.parent.mkdir(parents=True, exist_ok=True)
    if stop_file:
        stop_file.parent.mkdir(parents=True, exist_ok=True)

    if not backlog_path.exists():
        print(f"ERROR: backlog file not found: {backlog_path}", file=sys.stderr)
        return 2

    state = load_state(state_path)
    attempts: Dict[str, int] = dict(state.get("attempts", {}))
    run_records: List[Dict[str, object]] = list(state.get("runs", []))

    start_time = time.time()
    max_duration_seconds = None
    if args.max_duration:
        max_duration_seconds = parse_duration_seconds(args.max_duration)

    if args.test_prompt:
        stop_flags = StopFlags()
        signal.signal(signal.SIGINT, stop_flags.request_stop)
        signal.signal(signal.SIGTERM, stop_flags.request_stop)
        for iteration in range(1, args.test_iterations + 1):
            if should_stop(stop_flags, stop_file):
                print("Stop requested. Exiting test loop.")
                break
            if wait_if_paused(stop_flags, pause_file, stop_file, args.pause_check_seconds):
                print("Stop requested while paused. Exiting test loop.")
                break
            run_stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
            run_dir = runs_dir / f"test-iter-{iteration:03d}-{run_stamp}"
            run_dir.mkdir(parents=True, exist_ok=True)
            prompt = args.test_prompt.strip()
            print(f"[test {iteration}] running backend={args.backend}")
            if args.backend == "codex":
                exit_code = run_codex_once(repo_root, run_dir, prompt, args.model, args.sandbox)
            else:
                exit_code = run_claude_once(repo_root, run_dir, prompt, args.model)
            record = {
                "iteration": iteration,
                "package_id": "TEST",
                "attempt": iteration,
                "exit_code": exit_code,
                "status_after": "test",
                "run_dir": str(run_dir),
                "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
                "backend": args.backend,
            }
            run_records.append(record)
            state = {"attempts": attempts, "runs": run_records}
            save_state(state_path, state)
        save_state(state_path, {"attempts": attempts, "runs": run_records})
        return 0

    stop_flags = StopFlags()
    signal.signal(signal.SIGINT, stop_flags.request_stop)
    signal.signal(signal.SIGTERM, stop_flags.request_stop)

    for iteration in range(1, args.max_iterations + 1):
        if should_stop(stop_flags, stop_file):
            print("Stop requested. Supervisor exiting.")
            break
        if wait_if_paused(stop_flags, pause_file, stop_file, args.pause_check_seconds):
            print("Stop requested while paused. Supervisor exiting.")
            break
        if max_duration_seconds is not None:
            elapsed = time.time() - start_time
            if elapsed >= max_duration_seconds:
                print("Max duration reached. Supervisor exiting.")
                break
        lines, packages = parse_backlog(backlog_path)
        pkg = choose_next_package(packages)

        if pkg is None:
            print("No unblocked todo/in_progress packages found. Supervisor exiting.")
            break

        if args.dry_run:
            print(f"Next package: {pkg.id} - {pkg.title} (status={pkg.status})")
            return 0

        attempts[pkg.id] = attempts.get(pkg.id, 0) + 1
        attempt_no = attempts[pkg.id]

        run_stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        run_dir = runs_dir / f"iter-{iteration:03d}-{pkg.id}-attempt-{attempt_no}-{run_stamp}"
        run_dir.mkdir(parents=True, exist_ok=True)

        latest_session = find_latest_session_file(sessions_dir)
        prompt = build_prompt(repo_root, pkg, latest_session)

        print(f"[iter {iteration}] running {pkg.id} attempt {attempt_no} (backend={args.backend})")
        if args.backend == "codex":
            exit_code = run_codex_once(repo_root, run_dir, prompt, args.model, args.sandbox)
        else:
            exit_code = run_claude_once(repo_root, run_dir, prompt, args.model)

        if should_stop(stop_flags, stop_file):
            print("Stop requested after agent run. Supervisor exiting.")
            state = {"attempts": attempts, "runs": run_records}
            save_state(state_path, state)
            break

        lines_after, packages_after = parse_backlog(backlog_path)
        after_map = {p.id: p for p in packages_after}
        after_pkg = after_map.get(pkg.id)
        after_status = after_pkg.status if after_pkg else "unknown"

        record = {
            "iteration": iteration,
            "package_id": pkg.id,
            "attempt": attempt_no,
            "exit_code": exit_code,
            "status_after": after_status,
            "run_dir": str(run_dir),
            "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
            "backend": args.backend,
        }
        run_records.append(record)

        if after_status == "done":
            attempts[pkg.id] = 0
            print(f"[iter {iteration}] package {pkg.id} completed")
        else:
            print(f"[iter {iteration}] package {pkg.id} not done (status={after_status})")
            if after_pkg and mark_blocked_if_exceeded(
                backlog_path,
                lines_after,
                after_pkg,
                attempt_no,
                args.max_attempts_per_package,
            ):
                print(
                    f"[iter {iteration}] package {pkg.id} exceeded attempts; marked blocked in backlog"
                )

        state = {"attempts": attempts, "runs": run_records}
        save_state(state_path, state)

    save_state(state_path, {"attempts": attempts, "runs": run_records})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
