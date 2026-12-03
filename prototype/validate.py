"""Execute pytest suites against repo copies."""
import subprocess


def run_pytest(repo_root: str, timeout: int = 120) -> dict:
    p = subprocess.run(
        ["python3", "-m", "pytest", "-q", "--tb=no", "-p", "no:cacheprovider"],
        cwd=repo_root, capture_output=True, text=True, timeout=timeout,
    )
    tail = (p.stdout.strip().splitlines() or [""])[-1]
    return {
        "returncode": p.returncode,
        "passed": p.returncode == 0,
        "summary": tail,
        "stdout": p.stdout[-4000:],
        "stderr": p.stderr[-2000:],
    }
