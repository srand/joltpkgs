"""PKG-002: one version of each package, from a source pinned by its hash."""

import os
import re
import tempfile
import unittest
from unittest import mock

import recipes
from consumer import Consumer, errors, jolt

# The archives of a tag that GitHub, GitLab and cgit make.
_TAG = re.compile(
    r"https://github\.com/[^/]+/[^/]+/archive/refs/tags/[^/]+\.tar\.gz"
    r"|https://gitlab\.[^/]+/.+/-/archive/[^/]+/[^/]+\.tar\.gz"
    r"|https://git\.savannah\.gnu\.org/cgit/[^/]+\.git/snapshot/[^/]+\.tar\.gz"
)
_COMMIT = re.compile(r"/archive/[0-9a-f]{40}\.")


def field(task, name):
    return re.findall(rf'^\s*(?:http\.)?{name}\s*= "([^"]*)"', task.body, re.M)


def words(comment):
    return " ".join(comment.replace("#", " ").split())


SOURCES = [(ts, t) for ts in recipes.packages().values() for t in ts if t.is_source]


class Rules(unittest.TestCase):
    def test_rule_1_no_version_parameter(self):
        for tasks in recipes.packages().values():
            for task in tasks:
                with self.subTest(task=task.name):
                    self.assertNotRegex(task.body, r"param version\b")

    def test_rule_2_one_archive_over_https_with_its_hash(self):
        for _, task in SOURCES:
            with self.subTest(task=task.name):
                self.assertEqual(re.findall(r"use (rule\.[\w.]+)", task.body), ["rule.http.get"])
                (url,), (sha256,) = field(task, "url"), field(task, "sha256")
                self.assertTrue(url.startswith("https://"))
                self.assertRegex(sha256, r"^[0-9a-f]{64}$")

    def test_rule_3_another_archive_than_the_tags_has_its_reason(self):
        for _, task in SOURCES:
            (url,) = field(task, "url")
            if _TAG.fullmatch(url):
                continue
            with self.subTest(task=task.name):
                comment = words(task.comment)
                if _COMMIT.search(url):
                    self.assertRegex(comment, r"^A commit: ")
                else:
                    self.assertGreater(len(comment), 40)

    def test_rule_5_no_job_gets_the_network(self):
        for file in [*recipes.ROOT.glob("pkgs/*/jolt.build"), *recipes.ROOT.glob("rules/*.rules")]:
            with self.subTest(file=file.name):
                # qt.network is a library.
                self.assertNotRegex(file.read_text(), r"(?m)^\s*(?!#).*(?<!qt\.)\bnetwork\b")

    def test_rule_6_the_comment_names_the_version_of_the_url(self):
        for tasks, task in SOURCES:
            (url,) = field(task, "url")
            with self.subTest(task=task.name):
                name = _COMMIT.search(url)[0][9:16] if _COMMIT.search(url) else url
                comment = words(" ".join(t.comment for t in tasks if not t.is_source))
                versions = re.findall(r"[0-9a-f]{7}" if _COMMIT.search(url) else r"\d+(?:[.-]\d+)+", comment)
                plain = re.sub(r"[._-]", "", name)
                found = [re.sub(r"[._-]", "", v) for v in versions]
                if tasks[0].name == "sqlite.src":  # 3.54.1 is 3540100
                    found = ["{}{:02}{:02}00".format(*map(int, v.split("."))) for v in versions]
                self.assertTrue(any(v in plain for v in found), f"{versions} not in {name}")

    def test_rule_7_the_reason_says_what_the_project_publishes(self):
        for _, task in SOURCES:
            (url,) = field(task, "url")
            if not _TAG.fullmatch(url) and not _COMMIT.search(url):
                with self.subTest(task=task.name):
                    self.assertRegex(words(task.comment), r"signs it|publishes (the|their|no) ")

    def test_PKG_002_S04_gmp_says_why_it_uses_an_uploaded_file(self):
        self.assertIn("configure script", words(recipes.packages()["gmp"][0].comment))


class Scenarios(unittest.TestCase):
    def test_PKG_002_S01_an_empty_cache(self):
        with tempfile.TemporaryDirectory() as cache, mock.patch.dict(os.environ, XDG_CACHE_HOME=cache):
            with Consumer({}) as consumer:
                run = consumer.build("zlib")
                self.assertEqual(run.returncode, 0, errors(run))
                self.assertTrue(list(consumer.out("zlib").rglob("libz.a")))
                self.assertTrue(os.listdir(cache), "the build didn't use the empty cache")

    def test_PKG_002_S02_other_bytes_than_the_recipes_hash(self):
        expected = "0" * 64
        with Consumer({}) as consumer:
            recipe = consumer.root / "joltpkgs/pkgs/zlib/jolt.build"
            text = recipe.read_text()
            (actual,) = re.findall(r"[0-9a-f]{64}", text)
            recipe.write_text(text.replace(actual, expected))
            run = consumer.build("zlib")
            self.assertNotEqual(run.returncode, 0)
            self.assertIn(expected, errors(run))
            self.assertIn(actual, errors(run))
            self.assertFalse(list(consumer.root.glob(".jolt/out/*/zlib")))

    def test_PKG_002_S03_no_parameter_version(self):
        run = jolt("build", "zlib:version=1.2.13")
        self.assertNotEqual(run.returncode, 0)
        self.assertRegex(run.stdout + run.stderr, r'zlib.*no param\w* "?version')


if __name__ == "__main__":
    unittest.main()
