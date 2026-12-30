"""A workspace of a consumer, which includes joltpkgs and nothing else."""

import os
import pathlib
import shutil
import subprocess
import tempfile

import recipes

JOLT = os.environ.get("JOLT", "jolt")
CONFIG = "linux-amd64-gcc"

_WORKSPACE = """\
workspace {
  default_config = linux-amd64-gcc
  include        = ["joltpkgs"]
  rules          = "rules"
  nix { shell = "shell.nix" }
}

config linux-amd64-gcc {
  os        = "linux"
  arch      = "amd64"
  toolchain = "gcc"
}
"""


def jolt(*args, cwd=recipes.ROOT, env=None):
    return subprocess.run(
        [shutil.which(JOLT), *args], cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True, env=env
    )


class Consumer:
    """with Consumer({"jolt.build": ..., "main.c": ...}) as c: c.build("app")"""

    def __init__(self, files, shell="import ./joltpkgs/shell.nix", env=None):
        self.env = env
        self.files = {"jolt.workspace": _WORKSPACE, "shell.nix": shell + "\n", "rules/none.rules": "", **files}

    def __enter__(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="joltpkgs-")
        self.root = pathlib.Path(self._tmp.name)
        for name in ("pkgs", "rules"):
            shutil.copytree(recipes.ROOT / name, self.root / "joltpkgs" / name)
        for name in ("jolt.workspace", "shell.nix"):
            shutil.copy(recipes.ROOT / name, self.root / "joltpkgs" / name)
        for name, text in self.files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        jolt("fmt", cwd=self.root)
        return self

    def __exit__(self, *exc):
        self._tmp.cleanup()

    def build(self, *requests):
        return jolt("build", "-k", "-m", "-j", os.environ.get("JOLT_JOBS", "8"), *requests, cwd=self.root, env=self.env)

    def out(self, task):
        return self.root / ".jolt/out" / CONFIG / task

    def run(self, task):
        return subprocess.run([self.out(task) / "bin" / task], capture_output=True, text=True, timeout=60)


def errors(run):
    """The end of a failed command's output, without the jobs that succeeded."""
    lines = [l for l in (run.stdout + run.stderr).splitlines() if not l.startswith("succeeded")]
    return "\n".join(lines[-40:])
