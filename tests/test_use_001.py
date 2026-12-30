"""USE-001: joltpkgs in the workspace of a consumer.

The consumers here have no Nix shell and no more on PATH than the programs
that README.md lists, which the machine that runs the tests has to have.
"""

import contextlib
import functools
import hashlib
import http.server
import os
import pathlib
import re
import shutil
import ssl
import subprocess
import sys
import tarfile
import tempfile
import threading
import unittest

import recipes
from consumer import Consumer, errors

sys.path.insert(0, str(recipes.ROOT / "scripts"))
import check_programs  # noqa: E402

GCC = ["gcc", "g++", "ar"]
CMAKE = [*GCC, "cmake", "ninja"]

CONFIG = """
config linux-amd64-gcc {
  os        = "linux"
  arch      = "amd64"
  toolchain = "gcc"
}
"""


def workspace(include):
    return f"workspace {{\n  default_config = linux-amd64-gcc\n  include        = [{include}]\n}}\n" + CONFIG


@contextlib.contextmanager
def machine(programs, **env):
    """The environment of a machine with these programs on PATH and no others."""
    with tempfile.TemporaryDirectory() as bin:
        for program in programs:
            os.symlink(shutil.which(program), pathlib.Path(bin) / program)
        yield {"HOME": os.environ["HOME"], "PATH": bin, **env}


@contextlib.contextmanager
def https(directory):
    """Serves a directory; yields the server's address and its CA's file."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        openssl = lambda *args: subprocess.run(["openssl", *args], check=True, capture_output=True, cwd=tmp)  # noqa: E731
        key = ["-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes"]
        openssl("req", "-x509", *key, "-keyout", "ca.key", "-out", "ca.pem", "-days", "2", "-subj", "/CN=test CA")
        openssl("req", *key, "-keyout", "key.pem", "-out", "csr.pem", "-subj", "/CN=localhost")
        (tmp / "ext").write_text("subjectAltName=DNS:localhost\n")
        openssl("x509", "-req", "-in", "csr.pem", "-CA", "ca.pem", "-CAkey", "ca.key", "-days", "2",
                "-extfile", "ext", "-out", "cert.pem")

        class Handler(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=directory))
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(tmp / "cert.pem", tmp / "key.pem")
        server.socket = context.wrap_socket(server.socket, server_side=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            yield f"https://localhost:{server.server_port}", tmp / "ca.pem"
        finally:
            server.shutdown()
            server.server_close()


class Rules(unittest.TestCase):
    def test_rule_5_the_readme_lists_the_programs_of_single_packages(self):
        self.assertEqual(list(check_programs.differences(recipes.ROOT)), [])

    def test_rule_5_the_readme_lists_the_programs_of_each_build_system(self):
        readme = (recipes.ROOT / "README.md").read_text()
        systems = {"CMake": ["cmake", "ninja"], "Meson": ["meson", "ninja", "sh", "cp"],
                   "Autotools": ["make", "perl", "m4", "autoreconf", "libtoolize", "sed"]}
        for system, programs in systems.items():
            (row,) = re.findall(rf"(?m)^\| {system} \| (.*) \|$", readme)
            for program in programs:
                with self.subTest(system=system, program=program):
                    self.assertIn(f"`{program}`", row)

    def test_USE_001_S06_a_program_that_the_readme_does_not_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            shutil.copytree(recipes.ROOT / "pkgs", root / "pkgs")
            shutil.copy(recipes.ROOT / "README.md", root)
            recipe = root / "pkgs/zlib/jolt.build"
            text = recipe.read_text()
            recipe.write_text(re.sub(r"(use rule\.cmake) \{", r"\1 {\n    use host.python3", text, count=1))
            self.assertNotEqual(recipe.read_text(), text)
            script = recipes.ROOT / "scripts/check_programs.py"
            run = subprocess.run([sys.executable, script, root], capture_output=True, text=True)
            self.assertEqual(run.returncode, 1)
            self.assertRegex(run.stdout, r"zlib.*python3")


class Scenarios(unittest.TestCase):
    APP = 'task app {\n  use rule.cxx.executable\n  requires    = [%s]\n  cxx.sources = ["main.%s"]\n}\n'
    ZLIB_C = '#include <zlib.h>\nint main(void) { return zlibVersion()[0] != \'1\'; }\n'

    def test_USE_001_S01_the_first_package(self):
        files = {
            "jolt.workspace": workspace('"joltpkgs"'),
            "jolt.build": self.APP % ("fmt", "cpp"),
            "main.cpp": '#include <fmt/core.h>\nint main() { fmt::print("{}\\n", 42); }\n',
        }
        with machine(CMAKE) as env, Consumer(files, env=env) as consumer:
            run = consumer.build("app")
            self.assertEqual(run.returncode, 0, errors(run))
            self.assertEqual(consumer.run("app").stdout, "42\n")

    def include_archive(self, **tar_options):
        """Builds zlib from an archive of joltpkgs on a server."""
        with tempfile.TemporaryDirectory() as served:
            archive = pathlib.Path(served) / "revision.tar.gz"
            with tarfile.open(archive, "w:gz", **tar_options) as tar:
                for name in ("jolt.workspace", "rules", "pkgs"):
                    tar.add(recipes.ROOT / name, f"joltpkgs-revision/{name}")
            sha256 = hashlib.sha256(archive.read_bytes()).hexdigest()
            with https(served) as (address, ca), machine(CMAKE) as env:
                # nixpkgs' OpenSSL, which jolt has, reads NIX_SSL_CERT_FILE.
                env.update(NIX_SSL_CERT_FILE=self.bundle(ca), SSL_CERT_FILE=self.bundle(ca))
                include = f'{{ url = "{address}/revision.tar.gz", sha256 = "{sha256}" }}'
                with Consumer({"jolt.workspace": workspace(include)}, env=env) as consumer:
                    shutil.rmtree(consumer.root / "joltpkgs")
                    run = consumer.build("zlib")
                    self.assertEqual(run.returncode, 0, errors(run))
                    self.assertTrue(list(consumer.out("zlib").rglob("libz.a")))

    def test_USE_001_S02_a_pinned_revision(self):
        self.include_archive()

    # Jolt takes the header for a second top-level entry, and then finds no
    # jolt.workspace at the archive's root. Remove the mark when it's fixed.
    @unittest.expectedFailure
    def test_USE_001_S02_an_archive_as_github_makes_it(self):
        """git archive, and so GitHub, starts it with a header of the commit."""
        self.include_archive(format=tarfile.PAX_FORMAT, pax_headers={"comment": "0" * 40})

    @staticmethod
    def bundle(ca):
        """The machine's certificates and the test's, in one file."""
        both = ca.with_name("bundle.pem")
        system = pathlib.Path(ssl.get_default_verify_paths().cafile or "/etc/ssl/certs/ca-certificates.crt")
        both.write_text(ca.read_text() + (system.read_text() if system.exists() else ""))
        return str(both)

    def test_USE_001_S03_a_missing_host_program(self):
        with tempfile.TemporaryDirectory() as cache, machine([*CMAKE, "uname"], XDG_CACHE_HOME=cache) as env:
            with Consumer({"jolt.workspace": workspace('"joltpkgs"')}, env=env) as consumer:
                run = consumer.build("libjpeg_turbo")
                self.assertNotEqual(run.returncode, 0)
                self.assertRegex(errors(run), r'"nasm" isn\'t on the PATH')

    def test_USE_001_S04_a_namespace(self):
        files = {
            "jolt.workspace": workspace('{ dir = "joltpkgs", namespace = "pkgs" }'),
            "jolt.build": 'task zlib {\n  use rule.cxx.library\n  cxx.sources = ["own.c"]\n}\n\n'
            + self.APP % ("pkgs.zlib", "c"),
            "own.c": "int own(void) { return 1; }\n",
            "main.c": self.ZLIB_C,
        }
        with machine(CMAKE) as env, Consumer(files, env=env) as consumer:
            run = consumer.build("app")
            self.assertEqual(run.returncode, 0, errors(run))
            self.assertEqual(consumer.run("app").returncode, 0)

    def test_USE_001_S05_a_name_clash(self):
        files = {
            "jolt.workspace": workspace('"joltpkgs"'),
            "jolt.build": 'task zlib {\n  use rule.cxx.library\n  cxx.sources = ["own.c"]\n}\n\n'
            + 'task other {\n  use rule.cxx.library\n  cxx.sources = ["own.c"]\n}\n',
            "own.c": "int own(void) { return 1; }\n",
        }
        with machine(CMAKE) as env, Consumer(files, env=env) as consumer:
            run = consumer.build("other")
            self.assertNotEqual(run.returncode, 0)
            self.assertRegex(errors(run), r'"zlib" is defined twice: at jolt\.build.* and joltpkgs/pkgs/zlib/jolt\.build')


if __name__ == "__main__":
    unittest.main()
