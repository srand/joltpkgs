"""Reads the recipes of pkgs/ well enough to check their conventions."""

import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

_TASK = re.compile(
    r"^(?P<comment>(?:#[^\n]*\n)*)"
    r"task (?P<name>[\w.]+)(?: : (?P<base>[\w.]+))? \{\n"
    r"(?P<body>.*?)^\}",
    re.M | re.S,
)


class Task:
    def __init__(self, directory, match):
        self.directory = directory
        self.name = match["name"]
        self.base = match["base"]
        self.comment = match["comment"]
        self.body = match["body"]

    @property
    def is_source(self):
        return self.name.endswith(".src")

    @property
    def is_virtual(self):
        return self.name.startswith("virtual.")


def parse(directory, text):
    return [Task(directory, m) for m in _TASK.finditer(text)]


def packages(root=ROOT):
    """The tasks of each package directory, in the order of its recipe."""
    return {
        recipe.parent.name: parse(recipe.parent.name, recipe.read_text())
        for recipe in sorted(root.glob("pkgs/*/jolt.build"))
    }


def main_task(tasks):
    """The package's main task: the first that is neither source nor virtual."""
    return next(t for t in tasks if not t.is_source and not t.is_virtual)
