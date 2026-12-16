#!/usr/bin/env python3
#
"""Run a game with my favorite sugar.

devildaggers: bottle.py -w 852 -h 480 -W 852 -H 480 --scaler "integer" --nested-refresh 360 --force-grab-cursor --mangoapp --fullscreen -- %command%
deadcells: LD_PRELOAD="" gamescope -W 1920 -H 1080 -r 120 --scaler auto --filter fsr --mangoapp -- %command%
"""

import shutil
import subprocess
import sys
import os

from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule

DEPENDENCIES = ["gamescope"]

SUPPRESSED_MESSAGES = [
    "got the same buffer committed twice, ignoring.",
    "Could not resolve keysym",
    "Loading scripts from:",
    "Running script file",
    "LD_PRELOAD cannot be preloaded (wrong ELF class: ELFCLASS32)",
]

console = Console()


def log(title: str, body: str) -> None:
    console.print(Panel(body, title=title, expand=True))


def should_suppress(line: str) -> bool:
    return any(msg in line for msg in SUPPRESSED_MESSAGES)


def main(args: list[str]) -> int:
    cmd = ["gamescope", *args]
    env = {
        **os.environ,
        "LD_PRELOAD": "",
        "STEAM_COMPAT_LAUNCHER_SERVICE": "0",
        "PROTON_ENABLE_WAYLAND": "1",
    }

    console.print(f"[dim]+ env LD_PRELOAD='' {' '.join(cmd)}[/dim]")

    proc = subprocess.Popen(
        cmd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )

    for line in proc.stdout:
        if not should_suppress(line):
            sys.stdout.write(line)

    return proc.wait()


if __name__ == "__main__":
    if missing := [dep for dep in DEPENDENCIES if shutil.which(dep) is None]:
        print(
            f"Required dependencies are missing: {' '.join(missing)}",
            file=sys.stderr,
        )
        sys.exit(1)

    args = sys.argv[1:]

    console.print(Rule())
    log("Launching command", " ".join(args))
    rc = main(args)
    console.print(Rule())

    sys.exit(rc)
