"""Prompt for ClearClaim demo credentials and run the live Layer 1 tests."""

import argparse
import getpass
import os
from pathlib import Path
import subprocess
import sys
import warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", action="store_true", help="Generate the HTML report.")
    args = parser.parse_args()

    env = os.environ.copy()
    for persona, role in (("ANANYA", "employee"), ("ARJUN", "contractor")):
        email_var = f"CLEARCLAIM_{persona}_EMAIL"
        password_var = f"CLEARCLAIM_{persona}_PASSWORD"
        if env.get(email_var, "").strip() and env.get(password_var):
            continue
        if not sys.stdin.isatty() or not sys.stderr.isatty():
            print(f"Set {email_var} and {password_var} or run this command in PowerShell.", file=sys.stderr)
            return 2

        label = f"{persona.title()} ({role})"
        try:
            if not env.get(email_var, "").strip():
                env[email_var] = input(f"{label} demo email: ").strip()
            if not env.get(password_var):
                with warnings.catch_warnings():
                    warnings.simplefilter("error", getpass.GetPassWarning)
                    env[password_var] = getpass.getpass(f"{label} demo password: ")
        except getpass.GetPassWarning:
            print("Password input could not be masked. Set the credentials as environment variables.", file=sys.stderr)
            return 2
        except (EOFError, KeyboardInterrupt):
            print("\nCredential setup cancelled.", file=sys.stderr)
            return 2

        if not env[email_var] or not env[password_var]:
            print(f"Enter both the email and password for {label}.", file=sys.stderr)
            return 2

    command = [sys.executable, "-m", "pytest", "-v", "tests/test_layer1_evals.py"]
    if args.report:
        command.extend(["--html=reports/module1_build_v1_report.html", "--self-contained-html"])
    return subprocess.run(command, cwd=Path(__file__).resolve().parent, env=env).returncode


if __name__ == "__main__":
    raise SystemExit(main())
