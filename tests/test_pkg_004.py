"""PKG-004: a package works once a task requires it."""

import re
import subprocess
import unittest

import recipes
import smoke
from consumer import Consumer, errors
from test_pkg_003 import TOOLS

_LZ4_RULE = """\
rule pack {
  param file: path
  tool lz4 = task lz4
  job {
    inputs  = [file]
    outputs = ["packed.lz4"]
    run     = ["${lz4}", "-q", file, "${out}/packed.lz4"]
  }
  export packed { files = outputs(".lz4") }
}
"""

_BISON_RULE = """\
rule parser {
  param grammar: path
  tool bison = task bison
  job {
    inputs  = [grammar]
    outputs = ["parser.c"]
    run     = ["${bison}", "-o", "${out}/parser.c", grammar]
  }
  export sources { files = outputs(".c") }
}
"""

_CMAKE_FFI = """\
cmake_minimum_required(VERSION 3.20)
project(app C)
find_package(PkgConfig REQUIRED)
pkg_check_modules(FFI REQUIRED IMPORTED_TARGET libffi)
add_executable(app main.c)
target_link_libraries(app PkgConfig::FFI)
install(TARGETS app)
"""

_MESON_FFI = """\
project('app', 'c')
executable('app', 'main.c', dependencies: dependency('libffi'), install: true)
"""

_CMAKE_ZLIB = """\
cmake_minimum_required(VERSION 3.20)
project(app C)
find_package(ZLIB REQUIRED)
message(STATUS "zlib is ${ZLIB_VERSION_STRING} in ${ZLIB_INCLUDE_DIRS}")
add_executable(app main.c)
target_link_libraries(app ZLIB::ZLIB)
install(TARGETS app)
"""


def _program(requires, source="main.cpp"):
    return (
        "task app {\n  use rule.cxx.executable\n"
        f'  requires    = [{requires}]\n  cxx.sources = ["{source}"]\n}}\n'
    )


def _project(rule, requires):
    return (
        f"task app {{\n  use rule.{rule} {{\n    srcdir   = \"project\"\n"
        f'    programs = ["app"]\n  }}\n  requires = [{requires}]\n}}\n'
    )


# The version of zlib that its recipe names.
ZLIB = re.search(r"zlib (\d[\d.]*\d)", recipes.main_task(recipes.packages()["zlib"]).comment)[1]


class EveryLibrary(unittest.TestCase):
    """Rules 1, 2, 5 and 6: a program per package and form builds and runs."""

    def test_every_library_package_has_a_program(self):
        names = {t.name for ts in recipes.packages().values() for t in ts if not t.is_source}
        # Test frameworks have theirs with the framework's main().
        covered = set(smoke.PROGRAMS) | smoke.WITHOUT_PROGRAM | TOOLS | {"protobuf", "catch2", "google.test", "grpc"}
        self.assertEqual(names, covered)

    def test_programs_build_and_run(self):
        tasks = {t.name: t for ts in recipes.packages().values() for t in ts}
        files, apps, build = {}, {}, []
        for name in smoke.PROGRAMS:
            extension, text = smoke.source(name)
            files[f"src/{name}.{extension}"] = text
            task = tasks[name]
            both = "param shared" in (tasks[task.base] if task.base else task).body
            for shared in ("false", "true") if both else (None,):
                app = "app_" + name.replace(".", "_") + ("_shared" if shared == "true" else "")
                apps[app] = name
                form = f" {{ shared = {shared} }}" if shared else ""
                build.append(
                    f"task {app} {{\n  use rule.cxx.executable\n  requires = [{name}{form}]\n"
                    f'  cxx.sources = ["src/{name}.{extension}"]\n}}\n'
                )
        files["jolt.build"] = "\n".join(build)
        with Consumer(files) as consumer:
            run = consumer.build(*apps)
            self.assertNotIn("not in canonical format", run.stdout + run.stderr)
            for app in apps:
                with self.subTest(app=app):
                    program = consumer.out(app) / "bin" / app
                    self.assertTrue(program.is_file(), f"{app} wasn't built")
                    ran = consumer.run(app)
                    self.assertEqual(ran.returncode, 0, ran.stdout[-500:] + ran.stderr[-500:])
            self.assertEqual(run.returncode, 0, errors(run))



_STRCAT = """\
#include <absl/strings/str_cat.h>
#include <cstdio>
int main() { std::puts(absl::StrCat("a", 1).c_str()); }
"""


# A plugin of protoc reads a CodeGeneratorRequest: one for an empty a.proto.
_PLUGIN_REQUEST = r"\012\007a.proto\172\011\012\007a.proto"

# task: (a program, arguments that make it exit with 0)
_TOOLS = {
    "bison": ("bison", "--version"),
    "bzip2": ("bzip2", "--help"),
    "can_utils": ("candump", None),
    "capnproto": ("capnp", "--version"),
    "curl": ("curl", "--version"),
    "flatbuffers": ("flatc", "--version"),
    "gperf": ("gperf", "--version"),
    "grpc": ("grpc_cpp_plugin", ""),
    "libarchive": ("bsdtar", "--version"),
    "libgpiod": ("gpiodetect", "--version"),
    "llvm": ("llc", "--version"),
    "lz4": ("lz4", "--version"),
    "m4": ("m4", "--version"),
    "ncurses": ("tic", "-V"),
    "numactl": ("numactl", "--version"),
    "openssl": ("openssl", "version"),
    "patchelf": ("patchelf", "--version"),
    "protobuf": ("protoc", "--version"),
    "protobuf_c": ("protoc-gen-c", ""),
    "re2c": ("re2c", "--version"),
    "sqlite": ("sqlite3", "--version"),
}



class EveryProject(unittest.TestCase):
    """Rule 3: a CMake and a Meson project find and link each package."""

    def test_every_library_package_says_how_it_is_found(self):
        self.assertEqual(set(smoke.PROGRAMS), set(smoke.FINDS) | smoke.FOUND_BY_NOTHING)

    def test_cmake_and_meson_projects_build(self):
        tasks = {t.name: t for ts in recipes.packages().values() for t in ts}
        files, apps, build = {}, [], []
        for name in smoke.FINDS:
            task = tasks[name]
            both = "param shared" in (tasks[task.base] if task.base else task).body
            for shared in (False, True) if both else (None,):
                for rule, project in smoke.projects(name, shared).items():
                    app = "_".join([name.replace(".", "_"), rule] + (["shared"] if shared else []))
                    apps.append(app)
                    files.update({f"{app}/{file}": text for file, text in project.items()})
                    form = "" if shared is None else f" {{ shared = {str(shared).lower()} }}"
                    build.append(
                        f'task {app} {{\n  use rule.{rule} {{\n    srcdir   = "{app}"\n    programs = ["app"]\n  }}\n'
                        f"  requires = [{name}{form}]\n}}\n"
                    )
        files["jolt.build"] = "\n".join(build)
        with Consumer(files) as consumer:
            run = consumer.build(*apps)
            for app in apps:
                with self.subTest(app=app):
                    self.assertTrue(list(consumer.out(app).rglob("bin/app")), f"{app} wasn't built")
            self.assertEqual(run.returncode, 0, errors(run))



class WithTls(unittest.TestCase):
    """Rules 1 to 3 for the packages whose support for TLS is a parameter."""

    def test_programs_and_projects_build_and_run(self):
        files, build, programs, projects = {}, [], [], []
        for name, (param, _, _) in smoke.WITH_TLS.items():
            for shared in (False, True):
                extension, text = smoke.source(name, tls=True)
                requires = f"{name} {{ {param} = true, shared = {str(shared).lower()} }}"
                app = f"app_{name}" + ("_shared" if shared else "")
                files[f"src/{name}.{extension}"] = text
                programs.append(app)
                build.append(
                    f"task {app} {{\n  use rule.cxx.executable\n  requires    = [{requires}]\n"
                    f'  cxx.sources = ["src/{name}.{extension}"]\n}}\n'
                )
                for rule, project in smoke.projects(name, shared, tls=True).items():
                    app = "_".join([name, rule] + (["shared"] if shared else []))
                    projects.append(app)
                    files.update({f"{app}/{file}": text for file, text in project.items()})
                    build.append(
                        f'task {app} {{\n  use rule.{rule} {{\n    srcdir   = "{app}"\n    programs = ["app"]\n  }}\n'
                        f"  requires = [{requires}]\n}}\n"
                    )
        files["jolt.build"] = "\n".join(build)
        with Consumer(files) as consumer:
            run = consumer.build(*programs, *projects)
            for app in projects:
                with self.subTest(app=app):
                    self.assertTrue(list(consumer.out(app).rglob("bin/app")), f"{app} wasn't built")
            for app in programs:
                with self.subTest(app=app):
                    self.assertTrue((consumer.out(app) / "bin" / app).is_file(), f"{app} wasn't built")
                    ran = consumer.run(app)
                    self.assertEqual(ran.returncode, 0, ran.stdout[-500:] + ran.stderr[-500:])
            self.assertEqual(run.returncode, 0, errors(run))


_QT_MAIN = """\
#include <QApplication>
#include <QImageReader>
#include <QSqlDatabase>
#include <QSslSocket>
#include <QWidget>
#include <cstdio>
int main(int argc, char** argv) {
  QApplication app(argc, argv);
  QWidget window;
  window.show();
  std::FILE* out = std::fopen(argv[argc - 1], "w");
  std::fprintf(out, "%s jpeg %d sqlite %d tls %d\\n", qPrintable(QGuiApplication::platformName()),
              int(QImageReader::supportedImageFormats().contains("jpeg")),
              int(QSqlDatabase::isDriverAvailable("QSQLITE")), int(QSslSocket::supportsSsl()));
}
"""

_QT_RULE = """\
rule show {
  tool app = task app
  job {
    outputs = ["shown.txt"]
    run     = ["${app}", "-platform", "offscreen", "${out}/shown.txt"]
  }
  export shown { files = outputs("") }
}
"""

# A class with signals, for which CMake runs moc.
_QT_MOC = """\
#include <QCoreApplication>
#include <QObject>
class Counter : public QObject {
  Q_OBJECT
public:
  int n = 0;
signals:
  void counted();
};
int main(int argc, char** argv) {
  QCoreApplication app(argc, argv);
  Counter c;
  QObject::connect(&c, &Counter::counted, [&] { ++c.n; });
  emit c.counted();
  return c.n == 1 ? 0 : 1;
}
#include "main.moc"
"""

_QT_CMAKE = """\
cmake_minimum_required(VERSION 3.20)
project(moc CXX)
find_package(Qt6 COMPONENTS Core REQUIRED)
set(CMAKE_AUTOMOC ON)
add_executable(moc main.cpp)
target_link_libraries(moc Qt6::Core)
install(TARGETS moc)
"""


class Qt(unittest.TestCase):
    """Rules 1, 3 and 4 for Qt, whose plugins are loaded when a program runs."""

    def test_a_program_finds_the_plugins_in_a_job(self):
        build = (
            "task app {\n  requires = [qt.widgets, qt.network, qt.sql, qt.plugins]\n  use rule.cxx.executable\n"
            '  cxx.sources = ["main.cpp"]\n}\ntask shown {\n  requires = [qt.plugins]\n  use rule.show\n}\n'
        )
        with Consumer({"jolt.build": build, "main.cpp": _QT_MAIN, "rules/show.rules": _QT_RULE}) as consumer:
            run = consumer.build("shown")
            self.assertEqual(run.returncode, 0, errors(run))
            shown = next(consumer.out("shown").rglob("shown.txt"))
            self.assertEqual(shown.read_text(), "offscreen jpeg 1 sqlite 1 tls 1\n")

    def test_a_cmake_project_runs_moc(self):
        build = 'task app {\n  requires = [qt.core]\n  use rule.cmake {\n    opaque   = true\n    srcdir   = "project"\n    programs = ["moc"]\n  }\n}\n'
        with Consumer({"jolt.build": build, "project/main.cpp": _QT_MOC, "project/CMakeLists.txt": _QT_CMAKE}) as consumer:
            run = consumer.build("app")
            self.assertEqual(run.returncode, 0, errors(run))
            self.assertTrue(list(consumer.out("app").rglob("bin/moc")))


class EveryTool(unittest.TestCase):
    """Rule 4: a package's program runs as a tool, in each form."""

    def test_programs_run_as_tools(self):
        tasks = {t.name: t for ts in recipes.packages().values() for t in ts}
        rules, build, apps = [], [], []
        for name, (program, argument) in _TOOLS.items():
            self.assertIn(f'"{program}"', tasks[name].body)
            if argument is None:
                continue
            stdin = _PLUGIN_REQUEST.replace("\\", "\\\\") if name == "protobuf_c" else ""
            both = "param shared" in tasks[name].body
            for form in ("", " { shared = true }") if both else ("",):
                app = "tool_" + name + ("_shared" if form else "")
                rules.append(
                    f"rule {app} {{\n  use host.sh\n  tool t = task {name}{form}\n  job {{\n"
                    f'    outputs = ["ran"]\n    run     = ["${{host.sh}}", "-c", "printf \'{stdin}\' | \\"$1\\" {argument} > \\"$2/ran\\"", "sh", "${{t.{program}}}", "${{out}}"]\n'
                    f'  }}\n  export ran {{ files = outputs("ran") }}\n}}\n'
                )
                build.append(f"task {app} {{\n  use rule.{app}\n}}\n")
                apps.append(app)
        with Consumer({"rules/tools.rules": "\n".join(["host sh\n", *rules]), "jolt.build": "\n".join(build)}) as consumer:
            run = consumer.build(*apps)
            for app in apps:
                with self.subTest(tool=app):
                    self.assertTrue(list(consumer.out(app).rglob("ran")), f"{app} failed")
            self.assertEqual(run.returncode, 0, errors(run))


class Scenarios(unittest.TestCase):
    def output(self, files):
        """Builds app of a consumer's workspace and returns what it prints."""
        with Consumer(files) as consumer:
            self.build(consumer)
            ran = consumer.run("app")
            self.assertEqual(ran.returncode, 0, ran.stderr)
            return ran.stdout.strip()

    def build(self, consumer):
        run = consumer.build("app")
        self.assertEqual(run.returncode, 0, errors(run))

    def test_PKG_004_S01_a_program_with_two_libraries(self):
        source = """\
#include <fmt/core.h>
#include <zlib.h>
int main() { fmt::print("{}\\n", zlibVersion()); }
"""
        printed = self.output({"jolt.build": _program("fmt, virtual.zlib"), "main.cpp": source})
        self.assertEqual(printed, ZLIB)

    def test_PKG_004_S02_libraries_that_need_a_link_order(self):
        self.assertEqual(self.output({"jolt.build": _program("abseil"), "main.cpp": _STRCAT}), "a1")

    def test_PKG_004_S03_a_cmake_project_finds_a_package(self):
        source = "#include <stdio.h>\n#include <zlib.h>\nint main(void) { puts(zlibVersion()); }\n"
        files = {
            "jolt.build": _project("cmake", "virtual.zlib"),
            "project/CMakeLists.txt": _CMAKE_ZLIB,
            "project/main.c": source,
        }
        self.assertEqual(self.output_of_project(files), ZLIB)

    def output_of_project(self, files):
        with Consumer(files) as consumer:
            self.build(consumer)
            program = next(p for p in consumer.out("app").rglob("bin/app"))
            return subprocess.run([program], capture_output=True, text=True, check=True).stdout.strip()

    def test_PKG_004_S04_a_header_only_package(self):
        source = """\
#include <cstdio>
#include <nlohmann/json.hpp>
int main() { std::puts(nlohmann::json::parse("[1]").dump().c_str()); }
"""
        self.assertEqual(self.output({"jolt.build": _program("nlohmann.json"), "main.cpp": source}), "[1]")

    def test_PKG_004_S05_a_packages_program_is_a_tool(self):
        files = {
            "jolt.build": 'task app {\n  use rule.pack { file = "text" }\n}\n',
            "rules/pack.rules": _LZ4_RULE,
            "text": "a" * 1000,
        }
        with Consumer(files) as consumer:
            self.build(consumer)
            packed = next(consumer.out("app").rglob("packed.lz4")).read_bytes()
            self.assertEqual(packed[:4], b"\x04\x22\x4d\x18")

    def test_PKG_004_S06_the_shared_form_links_too(self):
        files = {"jolt.build": _program("abseil { shared = true }"), "main.cpp": _STRCAT}
        self.assertEqual(self.output(files), "a1")

    def test_PKG_004_S07_a_tool_that_needs_another_program(self):
        files = {
            "jolt.build": 'task app {\n  use rule.parser { grammar = "g.y" }\n}\n',
            "rules/parser.rules": _BISON_RULE,
            "g.y": "%%\ns: 'a';\n%%\n",
        }
        with Consumer(files) as consumer:
            self.build(consumer)
            parser = next(consumer.out("app").rglob("parser.c")).read_text()
            self.assertIn("yyparse", parser)

    def test_a_grpc_service_with_the_packages_code_generators(self):
        """protoc and the plugin of joltpkgs, whose code the libraries match."""
        files = {
            "jolt.build": """\
task app {
  pb = use rule.protobuf.cxx {
    protos          = ["hello.proto"]
    grpc            = true
    protoc          = task protobuf
    grpc_cpp_plugin = task grpc
  }
  use rule.cxx.executable { use pb }
  requires    = [grpc.cpp, protobuf.lib]
  cxx.sources += ["main.cpp"]
}
""",
            "hello.proto": """\
syntax = "proto3";
service Greeter { rpc Greet(Name) returns (Name); }
message Name { string name = 1; }
""",
            "main.cpp": """\
#include <grpcpp/grpcpp.h>
#include <cstdio>
#include "hello.grpc.pb.h"
struct Service : Greeter::Service {
  grpc::Status Greet(grpc::ServerContext*, const Name* in, Name* out) override {
    out->set_name("hello " + in->name());
    return grpc::Status::OK;
  }
};
int main() {
  Service service;
  int port = 0;
  auto server = grpc::ServerBuilder()
                    .AddListeningPort("127.0.0.1:0", grpc::InsecureServerCredentials(), &port)
                    .RegisterService(&service)
                    .BuildAndStart();
  if (!server) return 1;
  auto stub = Greeter::NewStub(grpc::CreateChannel("127.0.0.1:" + std::to_string(port), grpc::InsecureChannelCredentials()));
  grpc::ClientContext context;
  Name in, out;
  in.set_name("jolt");
  if (!stub->Greet(&context, in, &out).ok()) return 2;
  std::puts(out.name().c_str());
  server->Shutdown();
}
""",
        }
        self.assertEqual(self.output(files), "hello jolt")

    def _finds_libffi(self, rule, file, text):
        source = "#include <ffi.h>\nint main(void) { ffi_cif c; return ffi_prep_cif(&c, FFI_DEFAULT_ABI, 0, &ffi_type_void, 0); }\n"
        files = {"jolt.build": _project(rule, "libffi"), f"project/{file}": text, "project/main.c": source}
        self.assertEqual(self.output_of_project(files), "")

    def test_PKG_004_S08_cmake_finds_an_autotools_package(self):
        self._finds_libffi("cmake", "CMakeLists.txt", _CMAKE_FFI)

    def test_PKG_004_S08_meson_finds_an_autotools_package(self):
        self._finds_libffi("meson", "meson.build", _MESON_FFI)

    def test_PKG_004_S09_a_library_that_needs_the_maths_library(self):
        source = """\
#include <sqlite3.h>
int main(void) { sqlite3* d; return sqlite3_open(":memory:", &d); }
"""
        self.output({"jolt.build": _program("sqlite", "main.c"), "main.c": source})

if __name__ == "__main__":
    unittest.main()
