#!/usr/bin/env python3
"""Checks README.md's list of the host programs that single packages need.

It fails when the list isn't what the recipes grant with use host.<name>,
naming the package and the program (USE-001 rule 5).

  scripts/check_programs.py [directory]    # default: this repository
"""

import pathlib
import re
import sys

HEADING = "### Programs of single packages"


def granted(root):
    """The programs that each package's recipe grants, by its main task."""
    found = {}
    for recipe in sorted(root.glob("pkgs/*/jolt.build")):
        code = re.sub(r"(?m)^\s*#.*$", "", recipe.read_text())
        programs = set(re.findall(r"\buse host\.([\w.+-]+)", code))
        if programs:
            tasks = re.findall(r"(?m)^task ([\w.]+)", code)
            main = next(t for t in tasks if not t.endswith(".src") and not t.startswith("virtual."))
            found[main] = programs
    return found


def listed(root):
    """The rows of README.md's table: | package | `program`, ... |"""
    text = (root / "README.md").read_text()
    if HEADING not in text:
        sys.exit(f'README.md has no section "{HEADING}"')
    section = re.split(r"(?m)^#", text.split(HEADING, 1)[1])[0]
    rows = re.findall(r"(?m)^\| ([\w.]+) \| (`.*) \|$", section)
    return {package: set(re.findall(r"`([^`]+)`", programs)) for package, programs in rows}


def differences(root):
    recipes, readme = granted(root), listed(root)
    for package in sorted(recipes.keys() | readme.keys()):
        in_recipe, in_readme = recipes.get(package, set()), readme.get(package, set())
        for program in sorted(in_recipe - in_readme):
            yield f"{package}: its recipe grants {program}, which README.md doesn't list"
        for program in sorted(in_readme - in_recipe):
            yield f"{package}: README.md lists {program}, which its recipe doesn't grant"


if __name__ == "__main__":
    root = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent
    problems = list(differences(root))
    print("\n".join(problems) or "README.md lists the programs that the recipes grant")
    sys.exit(bool(problems))
