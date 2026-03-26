"""
PassthroughRunner — fixture runner for the Manta execution pipeline.

Tests a passthrough binary (reads stdin line-by-line, writes each line to stdout).
Source:
    use std::io::{self, BufRead, Write};
    fn main() {
        let stdin = io::stdin();
        let stdout = io::stdout();
        let mut out = stdout.lock();
        for line in stdin.lock().lines() {
            let line = line.expect("failed to read line");
            writeln!(out, "{}", line).expect("failed to write");
        }
    }

Used as a pre-built fixture for QUEUE_EXECUTOR=mock-stages — lets you test
the Docker execution pipeline without spending AI tokens on code generation.
"""

from __future__ import annotations

import time

from manta_sdk import BaseRunner, RunContext, RunResult, RunStatus, TestCaseResult

# (name, stdin_input, expected_in_stdout, expected_exit_code)
_TEST_CASES: list[tuple[str, str, str, int]] = [
    ("single_line", "Hello, World!\n", "Hello, World!", 0),
    ("multi_line", "Line 1\nLine 2\nLine 3\n", "Line 1", 0),
    ("empty_input", "", "", 0),
    ("special_chars", "!@#$%^&*()\n", "!@#$%^&*()", 0),
]


class PassthroughRunner(BaseRunner):
    """
    Fixture runner — simulates passthrough behavior in Python.

    We do NOT exec the SUT binary directly: the fixture wheel is used in
    QUEUE_EXECUTOR=mock-stages, where the uploaded binary may be a macOS
    Mach-O that cannot run inside the Linux Docker container. Instead we
    replicate passthrough logic (echo each stdin line to stdout) in Python
    so the pipeline fixture always produces deterministic, passing results.
    """

    async def execute(self, ctx: RunContext) -> RunResult:
        results: list[TestCaseResult] = []

        for name, stdin_input, expected, _exit in _TEST_CASES:
            start = time.perf_counter()
            # Simulate passthrough: echo each input line exactly as the binary would.
            output = "\n".join(line for line in stdin_input.splitlines())
            ok = expected in output or expected == ""
            status = RunStatus.PASSED if ok else RunStatus.FAILED
            err = None if ok else f"expected {expected!r} in {output!r}"
            duration = max(1, int((time.perf_counter() - start) * 1000))
            results.append(
                TestCaseResult(
                    name=name,
                    status=status,
                    duration_ms=duration,
                    error_message=err,
                    stdout=output,
                )
            )

        passed = sum(1 for r in results if r.status == RunStatus.PASSED)
        failed = len(results) - passed
        overall = RunStatus.PASSED if failed == 0 else RunStatus.FAILED
        return RunResult(
            run_id=ctx.run_id,
            status=overall,
            total_tests=len(results),
            passed=passed,
            failed=failed,
            test_cases=results,
        )
