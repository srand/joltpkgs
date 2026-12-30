"""PKG-001: names of packages, their tasks and their directories."""

import os
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest

import recipes

JOLT = os.environ.get("JOLT", "jolt")

# Tasks whose legacy name isn't below their package's main task (rules 2, 4).
LEGACY_NAMES = {"google.mock.main": "google.test"}


def jolt(*args, cwd=recipes.ROOT):
    return subprocess.run(
        [JOLT, *args], cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True
    )


class Rules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packages = recipes.packages()

    def each_package(self, check):
        """Runs check(directory, tasks, main task) for each package."""
        for directory, tasks in self.packages.items():
            with self.subTest(package=directory):
                check(directory, tasks, recipes.main_task(tasks))

    def test_every_task_is_read(self):
        listed = set(jolt("list").stdout.split())
        read = {t.name for tasks in self.packages.values() for t in tasks}
        self.assertEqual(read, listed)

    def test_rule_1_directory_is_named_after_the_main_task(self):
        def check(directory, _1, main):
            self.assertEqual(directory, main.name.replace(".", "_"))

        self.each_package(check)

    def test_rule_1_virtual_task_is_with_the_package_it_requires(self):
        def check(_0, tasks, main):
            for task in tasks:
                if task.is_virtual:
                    self.assertRegex(task.body, rf"requires = \[{re.escape(main.name)}\b")

        self.each_package(check)

    def test_rules_2_and_3_names_are_lower_case(self):
        def check(_0, tasks, _2):
            for task in tasks:
                self.assertRegex(task.name, r"^[a-z0-9_]+(\.[a-z0-9_]+)*$")

        self.each_package(check)

    def test_rule_4_further_tasks_are_below_the_main_task(self):
        def check(_0, tasks, main):
            for task in tasks:
                if task is main or task.is_source or task.is_virtual:
                    continue
                if LEGACY_NAMES.get(task.name) == main.name:
                    continue
                self.assertTrue(task.name.startswith(main.name + "."), task.name)

        self.each_package(check)

    def test_rule_5_virtual_task_uses_no_rule(self):
        def check(_0, tasks, _2):
            for task in tasks:
                if task.is_virtual:
                    self.assertNotRegex(task.body, r"\buse rule\.")

        self.each_package(check)

    def test_rule_6_source_task_is_named_after_the_main_task(self):
        def check(_0, tasks, main):
            self.assertEqual([t.name for t in tasks if t.is_source], [main.name + ".src"])

        self.each_package(check)

    def test_rule_7_comment_names_the_version(self):
        def check(_0, tasks, main):
            for task in tasks:
                if not task.is_source:
                    self.assertTrue(task.comment, f"{task.name} has no comment")
            self.assertRegex(main.comment, r"\d")

        self.each_package(check)


class Scenarios(unittest.TestCase):
    def test_PKG_001_S01_legacy_name_with_a_dash_and_a_slash(self):
        run = jolt("inspect", "protobuf.lib_lite")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("protobuf.lib_lite", run.stdout)

    def test_PKG_001_S02_virtual_package_gives_the_package_it_stands_for(self):
        with tempfile.TemporaryDirectory(prefix="joltpkgs-") as tmp:
            workspace = pathlib.Path(tmp)
            joltpkgs = workspace / "joltpkgs"
            for name in ("pkgs", "rules"):
                shutil.copytree(recipes.ROOT / name, joltpkgs / name)
            for name in ("jolt.workspace", "shell.nix"):
                shutil.copy(recipes.ROOT / name, joltpkgs / name)
            (workspace / "jolt.workspace").write_text(
                "workspace {\n"
                "  default_config = linux-amd64-gcc\n"
                '  include        = ["joltpkgs"]\n'
                '  nix { shell = "joltpkgs/shell.nix" }\n'
                "}\n\n"
                "config linux-amd64-gcc {\n"
                '  os        = "linux"\n'
                '  arch      = "amd64"\n'
                '  toolchain = "gcc"\n'
                "}\n"
            )
            (workspace / "jolt.build").write_text(
                "task app {\n"
                "  use rule.cxx.executable\n"
                "  requires    = [virtual.zlib]\n"
                '  cxx.sources = ["main.cpp"]\n'
                "}\n"
            )
            (workspace / "main.cpp").write_text(
                "#include <cstdio>\n#include <zlib.h>\n"
                "int main() { std::puts(zlibVersion()); }\n"
            )
            run = jolt("build", "app", cwd=workspace)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            app = workspace / ".jolt/out/linux-amd64-gcc/app/bin/app"
            version = subprocess.run([app], capture_output=True, text=True).stdout.strip()
        zlib = recipes.main_task(recipes.packages()["zlib"])
        self.assertIn(f"zlib {version},", zlib.comment)

    def test_PKG_001_S03_version_is_in_the_description(self):
        lz4 = recipes.main_task(recipes.packages()["lz4"])
        source = (recipes.ROOT / "pkgs/lz4/jolt.build").read_text()
        version = re.search(r"/tags/v([\d.]+)\.tar", source)[1]
        self.assertIn(f"LZ4 {version},", lz4.comment)

    def test_PKG_001_S04_recipe_is_where_the_name_says(self):
        recipe = recipes.ROOT / "pkgs/google_test/jolt.build"
        self.assertTrue(recipe.is_file(), recipe)
        self.assertIn("\ntask google.test {", recipe.read_text())


if __name__ == "__main__":
    unittest.main()
