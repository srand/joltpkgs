"""PKG-005: patches to upstream's source."""

import re
import subprocess
import unittest

import recipes
from consumer import Consumer, errors, jolt

PKGS = recipes.ROOT / "pkgs"
OUT = recipes.ROOT / ".jolt/out/linux-amd64-gcc"

# request: the links that its project makes and Jolt's edges can't
LINKS = {
    "libpng": {"lib/libpng.a": "libpng16.a"},
    "libpng:shared=true": {"lib/libpng.so": "libpng16.so"},
    "lz4": {"bin/lz4cat": "lz4", "bin/unlz4": "lz4"},
    "bzip2": {
        "bin/bunzip2": "bzip2", "bin/bzcat": "bzip2", "bin/bzcmp": "bzdiff",
        "bin/bzegrep": "bzgrep", "bin/bzfgrep": "bzgrep", "bin/bzless": "bzmore",
    },
    "capnproto": {"bin/capnpc": "capnp"},
}


def patched():
    """The recipe's text and patch files of each package that has patches."""
    return {
        d.parent.name: ((d.parent / "jolt.build").read_text(), sorted(d.iterdir()))
        for d in sorted(PKGS.glob("*/patches"))
    }


class Rules(unittest.TestCase):
    def test_rule_1_the_recipe_applies_each_patch_file_in_order(self):
        for package, (text, files) in patched().items():
            with self.subTest(package=package):
                self.assertEqual(re.findall(r'"patches/([^"]+)"', text), [f.name for f in files])
        for recipe in PKGS.glob("*/jolt.build"):
            with self.subTest(recipe=recipe.parent.name):
                self.assertEqual("rule.patch" in recipe.read_text(), (recipe.parent / "patches").is_dir())

    def test_rule_2_names_are_numbered(self):
        for package, (_, files) in patched().items():
            for number, file in enumerate(files, 1):
                with self.subTest(package=package, file=file.name):
                    self.assertRegex(file.name, rf"^{number:04}-[a-z0-9-]+\.patch$")

    def test_PKG_005_S01_a_comment_gives_the_reason(self):
        for package, (text, _) in patched().items():
            with self.subTest(package=package):
                self.assertRegex(text, r"(?m)^  # .*(\n  # .*)*\n  p = use rule\.patch \{")

    def test_PKG_005_S04_the_first_lines_say_where_a_patch_comes_from(self):
        for package, (_, files) in patched().items():
            for file in files:
                with self.subTest(package=package, file=file.name):
                    origin, upstream = file.read_text().splitlines()[:2]
                    self.assertRegex(origin, r"^Origin: (written for joltpkgs$|.*https://)")
                    self.assertRegex(upstream, r"^Upstream: (not submitted.*|.*https://.*)$")


_CMAKE = """\
cmake_minimum_required(VERSION 3.20)
project(app C)
find_library(PNG png REQUIRED)
find_library(Z z REQUIRED)
find_path(PNG_INCLUDE png.h REQUIRED)
get_filename_component(dir ${PNG} DIRECTORY)
add_executable(app main.c)
target_include_directories(app PRIVATE ${PNG_INCLUDE})
target_link_directories(app PRIVATE ${dir})
target_link_libraries(app -lpng ${Z} m)
install(TARGETS app)
"""

_BUILD = """\
task app {
  use rule.cmake
  requires       = [libpng]
  cmake.srcdir   = "src"
  cmake.programs = ["app"]
}
"""


class Scenarios(unittest.TestCase):
    def test_PKG_005_S02_a_patch_that_does_not_apply_fails_the_build(self):
        with Consumer({}) as consumer:
            name = "0001-no-usr-bin-file.patch"
            patch = consumer.root / "joltpkgs/pkgs/gmp/patches" / name
            patch.write_text(patch.read_text().replace("conftest.o", "another.o"))
            run = consumer.build("gmp")
            self.assertNotEqual(run.returncode, 0)
            self.assertIn(name, errors(run))

    def test_PKG_005_S03_a_project_links_with_lpng(self):
        main = "#include <png.h>\nint main(void) { return !png_access_version_number(); }\n"
        files = {"src/CMakeLists.txt": _CMAKE, "src/main.c": main, "jolt.build": _BUILD}
        with Consumer(files) as consumer:
            run = consumer.build("app")
            self.assertEqual(run.returncode, 0, errors(run))
            program = next(consumer.out("app").rglob("bin/app"))
            self.assertEqual(subprocess.run([program]).returncode, 0)

    def test_rule_5_the_links_of_the_projects_are_installed(self):
        run = jolt("build", *LINKS)
        self.assertEqual(run.returncode, 0, errors(run))
        for package, links in LINKS.items():
            install = OUT / package.replace(":", "+") / "cmake/install"
            for link, target in links.items():
                with self.subTest(package=package, link=link):
                    self.assertTrue((install / link).is_file())
                    self.assertEqual((install / link).read_bytes(), (install / link).with_name(target).read_bytes())

    def test_rule_5_capnp_finds_its_standard_schemas(self):
        rules = """\
host sh

rule schema {
  param shared: bool
  param schema: path
  use host.sh
  tool t = task capnproto { shared = shared }
  job {
    inputs  = [schema]
    outputs = ["ran"]
    run     = ["${host.sh}", "-c", "\\"$1\\" compile -o- \\"$2\\" > \\"$3/ran\\"", "sh", "${t.capnp}", "${schema}", "${out}"]
  }
  export ran { files = outputs("ran") }
}
"""
        build = "".join(
            f"task schema_{s} {{\n  use rule.schema {{\n    shared = {s}\n    schema = \"a.capnp\"\n  }}\n}}\n" for s in ("false", "true")
        )
        schema = '@0x934efea7f017fff0;\nusing Cxx = import "/capnp/c++.capnp";\n$Cxx.namespace("a");\n'
        with Consumer({"rules/schema.rules": rules, "jolt.build": build, "a.capnp": schema}) as consumer:
            run = consumer.build("schema_false", "schema_true")
            self.assertEqual(run.returncode, 0, errors(run))


if __name__ == "__main__":
    unittest.main()
