"""PKG-003: static and shared libraries."""

import re
import subprocess
import unittest

import recipes
from consumer import Consumer, errors, jolt

# Packages that are only a tool, and so have no form (rule 5).
TOOLS = {"bison", "can_utils", "gperf", "m4", "patchelf", "re2c"}

# Packages whose project builds them shared only (rule 6).
SHARED_ONLY = {"dbus", "libglvnd", "libva", "qt"}

PIC = ('"enable-pic"', '"CMAKE_POSITION_INDEPENDENT_CODE=ON"', '"--with-pic"', '"-fPIC"')


def has_library(task):
    return task.name == "abseil" or bool(re.search(r"\b(libs|pkgconfig)\s*=\s", task.body)) and task.name not in TOOLS


class Rules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mains = {d: recipes.main_task(ts) for d, ts in recipes.packages().items()}
        cls.tasks = {t.name: t for ts in recipes.packages().values() for t in ts}

    def each(self, check):
        for directory, main in self.mains.items():
            with self.subTest(package=directory):
                check(main)

    def test_rule_2_static_by_default(self):
        def check(main):
            default = re.search(r"param shared: bool = (\w+)", main.body)
            if default:
                self.assertEqual(default[1], "true" if main.name == "onetbb" else "false")

        self.each(check)
        self.assertIn("one\n  # scheduler", self.mains["onetbb"].body)

    def test_rule_3_position_independent_without_a_parameter(self):
        def check(main):
            self.assertNotIn("param pic", main.body)
            # Meson builds static libraries so by default (b_staticpic).
            if has_library(main) and "use rule.meson" not in main.body and "use rule." in main.body:
                self.assertTrue(any(p in main.body for p in PIC), "no option for position independent code")

        self.each(check)

    def test_rule_4_the_form_is_passed_on(self):
        def check(main):
            own = "param shared" in main.body
            for requires in re.findall(r"requires\s*\+?=\s*\[(.*?)\]", main.body, re.S):
                for name, args in re.findall(r"([\w.]+)(?:\s*\{([^}]*)\})?", requires):
                    task = self.tasks.get(name)
                    if task is None or "param shared" not in task.body:
                        continue
                    if own:
                        self.assertIn("shared = shared", args, name)
                    elif main.name in SHARED_ONLY:
                        self.assertIn("shared = true", args, name)
                    else:
                        self.assertNotIn("shared = true", args, name)

        self.each(check)

    def test_rule_5_no_form_without_a_library(self):
        def check(main):
            # The libraries of these are in other tasks of the package.
            if not has_library(main) and main.name not in ("boost", "grpc", "protobuf"):
                self.assertNotIn("param shared", main.body)

        self.each(check)

    def test_rule_6_one_form_is_named_in_the_comment(self):
        def check(main):
            if has_library(main) and "param shared" not in main.body:
                self.assertRegex(main.comment, "always shared" if main.name in SHARED_ONLY else "static")

        self.each(check)

    def test_options_added_after_the_use_block_count(self):
        """cmake.options += has no effect beside options in the use block."""

        def check(main):
            block = re.search(r"use rule\.\w+ \{\n(.*?)^  \}", main.body, re.M | re.S)
            if block and re.search(r"^\s+options\s*=", block[1], re.M):
                self.assertNotRegex(main.body, r"\w+\.options\s*\+=")

        self.each(check)


def libraries(task):
    root = recipes.ROOT / ".jolt/out/linux-amd64-gcc" / task
    return {p.name for p in root.rglob("lib*") if p.is_file()}


class Scenarios(unittest.TestCase):
    def built(self, request, directory):
        run = jolt("build", request)
        self.assertEqual(run.returncode, 0, errors(run))
        return libraries(directory)

    def test_PKG_003_S01_a_static_library_by_default(self):
        found = self.built("zlib", "zlib")
        self.assertIn("libz.a", found)
        self.assertFalse([f for f in found if ".so" in f])

    def test_PKG_003_S02_a_shared_library_on_request(self):
        found = self.built("zlib:shared=true", "zlib+shared=true")
        self.assertIn("libz.so", found)
        self.assertNotIn("libz.a", found)

    def test_PKG_003_S03_the_choice_reaches_the_packages_it_requires(self):
        shown = jolt("inspect", "libpng:shared=true").stdout
        self.assertIn("zlib:shared=true", shown)

    def test_PKG_003_S04_a_static_package_linked_into_a_shared_library(self):
        # Nix's gcc adds -fPIC by itself, unless its hardening is off.
        files = {
            "jolt.build": "task plugin {\n  use rule.cxx.library\n  cxx.shared  = true\n"
            '  requires    = [zlib, fmt]\n  cxx.sources = ["plugin.cpp"]\n}\n',
            "plugin.cpp": "#include <fmt/format.h>\n#include <zlib.h>\n#include <string>\n"
            'std::string version() { return fmt::format("{}", zlibVersion()); }\n',
        }
        shell = '(import ./joltpkgs/shell.nix).overrideAttrs { hardeningDisable = [ "all" ]; }'
        with Consumer(files, shell) as consumer:
            run = consumer.build("plugin")
            self.assertEqual(run.returncode, 0, errors(run))

    def test_PKG_003_S05_the_library_that_upstream_wants_shared(self):
        found = self.built("onetbb", "onetbb")
        self.assertTrue([f for f in found if f.startswith("libtbb.so")])
        self.assertNotIn("libtbb.a", found)

    def test_PKG_003_S06_a_shared_library_that_needs_another(self):
        files = {
            "jolt.build": "task app {\n  use rule.cxx.executable\n"
            '  requires    = [libpng { shared = true }]\n  cxx.sources = ["main.c"]\n}\n',
            "main.c": "#include <png.h>\nint main(void) {\n"
            "  return !png_create_read_struct(PNG_LIBPNG_VER_STRING, 0, 0, 0);\n}\n",
        }
        with Consumer(files) as consumer:
            run = consumer.build("app")
            self.assertEqual(run.returncode, 0, errors(run))
            beside = {p.name for p in (consumer.out("app") / "lib").iterdir()}
            self.assertLessEqual({"libpng16.so", "libz.so"}, beside)
            ran = consumer.run("app")
            self.assertEqual(ran.returncode, 0, ran.stderr)

    def test_PKG_003_S07_both_forms_in_one_program_are_unsupported(self):
        readme = " ".join((recipes.ROOT / "README.md").read_text().split())
        self.assertIn("Use one form of a package in a program, static or shared", readme)
        self.assertIn("two copies of the library", readme)

    def test_PKG_003_S08_a_package_that_comes_in_one_form(self):
        dbus = recipes.main_task(recipes.packages()["dbus"])
        self.assertNotIn("param shared", dbus.body)
        comment = " ".join(dbus.comment.replace("#", " ").split())
        self.assertIn("libdbus is always shared: the project builds it so", comment)


if __name__ == "__main__":
    unittest.main()
