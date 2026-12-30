"""The packages that choose code by processor get the code for x86-64.

CMake takes CMAKE_SYSTEM_PROCESSOR from uname. Without it the variable is
empty, and a project builds its slow or reduced form without saying so.
"""

import subprocess
import unittest

import recipes
from consumer import errors, jolt

OUT = recipes.ROOT / ".jolt/out/linux-amd64-gcc"

# package: (its static library, a symbol that only its x86-64 form defines)
SYMBOLS = {
    "blake3": ("libblake3.a", "blake3_compress_in_place_avx512"),
    "libpng": ("libpng16.a", "png_read_filter_row_sub3_sse2"),
    "wolfssl": ("libwolfssl.a", "Base64_Encode"),
    "zlib_ng": ("libz-ng.a", "slide_hash_avx2"),
}

# Packages whose CMake files read the processor and change what they build.
# The others that name it only do so for other compilers or processors, or
# take it from the compiler (abseil, xz, zlib_ng).
READ_THE_PROCESSOR = {
    "blake3", "c_ares", "libjpeg_turbo", "libpng", "lz4", "onetbb", "simdjson", "wolfssl",
}


class Processor(unittest.TestCase):
    def test_recipes_grant_uname(self):
        packages = recipes.packages()
        for package in sorted(READ_THE_PROCESSOR):
            with self.subTest(package=package):
                self.assertIn("use host.uname", recipes.main_task(packages[package]).body)

    def test_libraries_have_the_code_for_x86_64(self):
        run = jolt("build", *SYMBOLS)
        self.assertEqual(run.returncode, 0, errors(run))
        for package, (library, symbol) in SYMBOLS.items():
            with self.subTest(package=package):
                path = next((OUT / package).rglob(library))
                names = subprocess.run(["nm", "--defined-only", path], capture_output=True, text=True).stdout
                self.assertRegex(names, rf"\b{symbol}\b")


if __name__ == "__main__":
    unittest.main()
