"""One small program per library package, as its consumers would write it.

A C library's program is in C, so that it shows what a C program links.
"""

C, CXX = "c", "cpp"

# task: (language, includes, a statement that calls the library)
PROGRAMS = {
    "abseil": (CXX, ["absl/strings/str_cat.h", "absl/container/flat_hash_map.h"],
               'absl::flat_hash_map<int, int> m; m[1] = 2; if (absl::StrCat("a", m[1]) != "a2") return 1;'),
    "alsa_lib": (C, ["alsa/asoundlib.h"], "if (!snd_asoundlib_version()) return 1;"),
    "blake3": (C, ["blake3.h"], 'blake3_hasher h; blake3_hasher_init(&h); blake3_hasher_update(&h, "a", 1);'),
    "brotli": (C, ["brotli/encode.h", "brotli/decode.h"],
               "if (!BrotliEncoderVersion() || !BrotliDecoderVersion()) return 1;"),
    "bzip2": (C, ["bzlib.h"], "if (BZ2_bzlibVersion()[0] != '1') return 1;"),
    "c_ares": (C, ["ares.h"], "if (!ares_version(0)) return 1;"),
    "capnproto": (CXX, ["capnp/message.h"], "capnp::MallocMessageBuilder m; m.getRoot<capnp::AnyPointer>(); if (!m.sizeInWords()) return 1;"),
    "catch2.main": (CXX, ["catch2/catch_test_macros.hpp"], None),
    "cjson": (C, ["cjson/cJSON.h"], 'cJSON* j = cJSON_Parse("[1]"); if (!j) return 1; cJSON_Delete(j);'),
    "cista": (CXX, ["cista/serialization.h"], ""),
    "cli11": (CXX, ["CLI/CLI.hpp"], 'CLI::App a{"x"};'),
    "curl": (C, ["curl/curl.h"],
             "curl_version_info_data* v = curl_version_info(CURLVERSION_NOW); "
             "if (!(v->features & CURL_VERSION_SSL) || !(v->features & CURL_VERSION_HTTP2)) return 1;"),
    "cxxopts": (CXX, ["cxxopts.hpp"], 'cxxopts::Options o("a");'),
    "dbus": (C, ["dbus/dbus.h"], "int a, b, c; dbus_get_version(&a, &b, &c); if (a != 1) return 1;"),
    "doctest": (CXX, [], None),
    "double_conversion": (CXX, ["double-conversion/double-conversion.h"],
                          "char b[32]; double_conversion::StringBuilder s(b, 32); "
                          "double_conversion::DoubleToStringConverter::EcmaScriptConverter().ToShortest(1.5, &s); s.Finalize();"),
    "eigen": (CXX, ["Eigen/Dense"], "Eigen::Matrix2d m; m.setIdentity(); if (m.determinant() != 1) return 1;"),
    "fastfloat": (CXX, ["fast_float/fast_float.h"], 'const char* s = "1"; double d; fast_float::from_chars(s, s + 1, d);'),
    "flatbuffers": (CXX, ["flatbuffers/flatbuffers.h", "flatbuffers/idl.h"],
                    'flatbuffers::Parser p; if (!p.Parse("table A { x:int; }")) return 1;'),
    "fmt": (CXX, ["fmt/core.h"], 'fmt::print("{}\\n", 42);'),
    "freetype": (C, ["ft2build.h", "freetype/freetype.h"], "FT_Library l; if (FT_Init_FreeType(&l)) return 1; FT_Done_FreeType(l);"),
    "gflags": (CXX, ["gflags/gflags.h"], 'gflags::SetVersionString("1"); if (!*gflags::VersionString()) return 1;'),
    "glog": (CXX, ["glog/logging.h"], 'google::InitGoogleLogging("a"); LOG(INFO) << 1;'),
    "gmp": (C, ["gmp.h"], "mpz_t z; mpz_init_set_ui(z, 7); if (mpz_cmp_ui(z, 7)) return 1; mpz_clear(z);"),
    "google.benchmark": (CXX, ["benchmark/benchmark.h"], "benchmark::Shutdown();"),
    "google.mock.main": (CXX, ["gmock/gmock.h"], None),
    "google.test.main": (CXX, ["gtest/gtest.h"], None),
    "harfbuzz": (C, ["hb.h", "hb-ft.h"], "hb_buffer_t* b = hb_buffer_create(); hb_buffer_destroy(b); if (!hb_version_string()) return 1; (void)hb_ft_face_create;"),
    "hdf5": (C, ["hdf5.h", "hdf5_hl.h"], "unsigned a, b, c; if (H5get_libversion(&a, &b, &c) < 0) return 1; hsize_t d[1] = {1}; int v = 1; "
             'hid_t f = H5Fcreate("/dev/null/x", H5F_ACC_TRUNC, H5P_DEFAULT, H5P_DEFAULT); if (f >= 0) H5LTmake_dataset_int(f, "d", 1, d, &v);'),
    "hiredis": (C, ["hiredis/hiredis.h"], "redisReader* r = redisReaderCreate(); redisReaderFree(r);"),
    "inja": (CXX, ["inja/inja.hpp"], 'if (inja::render("a", nlohmann::json{}) != "a") return 1;'),
    "json_c": (C, ["json-c/json.h"], 'json_object* o = json_tokener_parse("[1.5]"); if (!o) return 1; json_object_put(o);'),
    "jsoncpp": (CXX, ["json/json.h"], 'Json::Value v; v["a"] = 1; if (v.toStyledString().empty()) return 1;'),
    "lcms2": (C, ["lcms2.h"], "cmsHPROFILE p = cmsCreate_sRGBProfile(); if (!p) return 1; cmsCloseProfile(p);"),
    "libdrm": (C, ["xf86drm.h"], "if (drmAvailable() > 1) return 1;"),
    "libedit": (C, ["stdio.h", "histedit.h", "editline/readline.h"], 'History* h = history_init(); if (!h) return 1; history_end(h); (void)readline;'),
    "libexpat": (C, ["expat.h"], "XML_Parser p = XML_ParserCreate(0); if (!p) return 1; XML_ParserFree(p);"),
    "libfastjson": (C, ["libfastjson/json.h"], 'struct fjson_object* o = fjson_tokener_parse("[1.5]"); if (!o) return 1; fjson_object_put(o);'),
    "libffi": (C, ["ffi.h"], "ffi_cif c; if (ffi_prep_cif(&c, FFI_DEFAULT_ABI, 0, &ffi_type_void, 0)) return 1;"),
    "libgpiod": (C, ["gpiod.h"], "if (!gpiod_api_version()) return 1;"),
    "libjpeg_turbo": (C, ["stdio.h", "jpeglib.h", "turbojpeg.h"], "struct jpeg_error_mgr e; jpeg_std_error(&e); tjhandle h = tjInitCompress(); if (!h) return 1; tjDestroy(h);"),
    "libmodbus": (C, ["modbus.h"], 'modbus_t* m = modbus_new_tcp("127.0.0.1", 1502); if (!m) return 1; modbus_free(m);'),
    "libogg": (C, ["ogg/ogg.h"], "ogg_sync_state s; ogg_sync_init(&s); ogg_sync_clear(&s);"),
    "libpciaccess": (C, ["pciaccess.h"], "(void)pci_system_init; pci_system_cleanup();"),
    "libpng": (C, ["png.h"], "png_structp p = png_create_read_struct(PNG_LIBPNG_VER_STRING, 0, 0, 0); if (!p) return 1; png_destroy_read_struct(&p, 0, 0);"),
    "libseccomp": (C, ["seccomp.h"], "if (!seccomp_version()) return 1;"),
    "libsocketcan": (C, ["libsocketcan.h"], 'int s; if (!can_get_state("none", &s)) return 1;'),
    "libsodium": (C, ["sodium.h"], "if (sodium_init() < 0) return 1;"),
    "libtiff": (C, ["tiffio.h"], "if (!TIFFGetVersion() || !TIFFIsCODECConfigured(COMPRESSION_WEBP) || !TIFFIsCODECConfigured(COMPRESSION_ZSTD)) return 1;"),
    "libunwind": (C, ["libunwind.h"], "unw_context_t c; unw_cursor_t u; unw_getcontext(&c); if (unw_init_local(&u, &c)) return 1;"),
    "libuv": (C, ["uv.h"], "uv_loop_t l; if (uv_loop_init(&l)) return 1; uv_loop_close(&l);"),
    "libva": (C, ["va/va.h", "va/va_drm.h"], "if (vaGetDisplayDRM(-1)) return 1; if (!vaErrorStr(0)) return 1;"),
    "libvorbis": (C, ["vorbis/codec.h", "vorbis/vorbisenc.h", "vorbis/vorbisfile.h"],
                  "vorbis_info i; vorbis_info_init(&i); if (vorbis_encode_init_vbr(&i, 2, 44100, 0.4f)) return 1; vorbis_info_clear(&i); (void)ov_open;"),
    "libwebp": (C, ["webp/decode.h", "webp/encode.h", "webp/mux.h", "webp/demux.h"],
                "if (!WebPGetEncoderVersion() || !WebPGetMuxVersion() || !WebPGetDemuxVersion()) return 1;"),
    "libxml2": (C, ["libxml/parser.h"], 'xmlDocPtr d = xmlReadMemory("<a/>", 4, 0, 0, 0); if (!d) return 1; xmlFreeDoc(d);'),
    "libxslt": (C, ["libxslt/xslt.h", "libexslt/exslt.h"], "xsltInit(); exsltRegisterAll(); xsltCleanupGlobals();"),
    "libyajl": (C, ["yajl/yajl_parse.h"], "yajl_callbacks c = {0}; yajl_handle h = yajl_alloc(&c, 0, 0); if (!h) return 1; yajl_free(h);"),
    "libyaml": (C, ["yaml.h"], "yaml_parser_t p; if (!yaml_parser_initialize(&p)) return 1; yaml_parser_delete(&p);"),
    "lz4": (C, ["lz4.h", "lz4frame.h"], "if (LZ4_versionNumber() < 1 || !LZ4F_getVersion()) return 1;"),
    "magic_enum": (CXX, ["magic_enum/magic_enum.hpp"], "enum class E { a }; if (magic_enum::enum_name(E::a) != \"a\") return 1;"),
    "mbedtls": (C, ["mbedtls/ssl.h", "psa/crypto.h"], "mbedtls_ssl_context s; mbedtls_ssl_init(&s); mbedtls_ssl_free(&s); if (psa_crypto_init()) return 1;"),
    "mpc": (C, ["mpc.h"], "mpc_t z; mpc_init2(z, 64); mpc_set_ui(z, 1, MPC_RNDNN); mpc_exp(z, z, MPC_RNDNN); mpc_clear(z);"),
    "mpfr": (C, ["mpfr.h"], "mpfr_t z; mpfr_init2(z, 64); mpfr_set_ui(z, 1, MPFR_RNDN); mpfr_exp(z, z, MPFR_RNDN); mpfr_clear(z);"),
    "ncurses": (C, ["curses.h", "panel.h", "form.h", "menu.h"], "if (!curses_version()) return 1; (void)new_panel; (void)new_form; (void)new_menu;"),
    "ng_log": (CXX, ["ng-log/logging.h"], 'nglog::InitializeLogging("a"); LOG(INFO) << 1;'),
    "nghttp2": (C, ["nghttp2/nghttp2.h"], "if (!nghttp2_version(0)) return 1;"),
    "nlohmann.json": (CXX, ["nlohmann/json.hpp"], 'if (nlohmann::json::parse("[1]").size() != 1) return 1;'),
    "nng": (C, ["nng/nng.h"], "if (!nng_version()) return 1;"),
    "numactl": (C, ["numa.h"], "if (numa_available() > 0) return 1;"),
    "onetbb": (CXX, ["oneapi/tbb.h"], "std::atomic<int> n{0}; oneapi::tbb::parallel_for(0, 9, [&](int) { ++n; }); if (n != 9) return 1;"),
    "openjpeg": (C, ["openjpeg.h"], "if (!opj_version()) return 1; opj_cparameters_t p; opj_set_default_encoder_parameters(&p);"),
    "openssl": (C, ["openssl/ssl.h", "openssl/evp.h"],
                "SSL_CTX* c = SSL_CTX_new(TLS_client_method()); if (!c) return 1; SSL_CTX_free(c); "
                'if (!EVP_Q_digest(NULL, "SHA256", NULL, "a", 1, (unsigned char[32]){0}, NULL)) return 1;'),
    "pcre2": (C, ["pcre2posix.h"], 'regex_t r; if (pcre2_regcomp(&r, "a+", 0)) return 1; pcre2_regfree(&r);'),
    "protobuf.lib": (CXX, ["google/protobuf/struct.pb.h"], 'google::protobuf::Struct s; (*s.mutable_fields())["a"].set_number_value(1); if (s.SerializeAsString().empty()) return 1;'),
    "protobuf.lib_compiler": (CXX, ["google/protobuf/compiler/command_line_interface.h"], "google::protobuf::compiler::CommandLineInterface c;"),
    "protobuf.lib_lite": (CXX, ["google/protobuf/arena.h"], "google::protobuf::Arena a; if (!google::protobuf::Arena::Create<int>(&a, 1)) return 1;"),
    "protobuf_c": (C, ["protobuf-c/protobuf-c.h"], "if (!protobuf_c_version()) return 1;"),
    "pugixml": (CXX, ["pugixml.hpp"], 'pugi::xml_document d; if (!d.load_string("<a/>")) return 1;'),
    "rapidjson": (CXX, ["rapidjson/document.h"], 'rapidjson::Document d; d.Parse("[1]"); if (!d.IsArray()) return 1;'),
    "re2": (CXX, ["re2/re2.h"], 'if (!RE2::FullMatch("aa", "a+")) return 1;'),
    "readline": (C, ["stdio.h", "readline/readline.h", "readline/history.h"], "using_history(); if (!rl_library_version) return 1; (void)readline;"),
    "simdjson": (CXX, ["simdjson.h"], 'simdjson::dom::parser p; if (p.parse("[1]", 3).error()) return 1;'),
    "spdlog": (CXX, ["spdlog/spdlog.h"], 'spdlog::info("{}", 1);'),
    "sqlite": (C, ["sqlite3.h"], 'sqlite3* d; if (sqlite3_open(":memory:", &d)) return 1; sqlite3_close(d);'),
    "tomlplusplus": (CXX, ["toml++/toml.hpp"], 'if (toml::parse("a = 1").size() != 1) return 1;'),
    "vulkan_headers": (C, ["vulkan/vulkan.h"], "VkApplicationInfo i; (void)i;"),
    "wolfssl": (C, ["wolfssl/options.h", "wolfssl/ssl.h"], "if (wolfSSL_Init() != WOLFSSL_SUCCESS) return 1; wolfSSL_Cleanup();"),
    "xerces_c": (CXX, ["xercesc/util/PlatformUtils.hpp"], "xercesc::XMLPlatformUtils::Initialize(); xercesc::XMLPlatformUtils::Terminate();"),
    "xorg.xorgproto": (C, ["X11/X.h"], "Window w = 0; (void)w;"),
    "xz": (C, ["lzma.h"], "if (!lzma_version_number()) return 1;"),
    "yaml_cpp": (CXX, ["yaml-cpp/yaml.h"], 'if (YAML::Load("[1]").size() != 1) return 1;'),
    "virtual.zlib": (C, ["zlib.h"], "if (!zlibVersion()) return 1;"),
    "zlib": (C, ["zlib.h"], "if (!zlibVersion()) return 1;"),
    "zlib_ng": (C, ["zlib-ng.h"], "if (!zlibng_version()) return 1;"),
    "zstd": (C, ["zstd.h"], "if (!ZSTD_versionNumber()) return 1;"),
}

# Packages that need more than a program: pybind11's headers include Python's,
# and nothing in joltpkgs provides those.
WITHOUT_PROGRAM = {"pybind11"}

_TESTS = {
    "doctest": "#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN\n#include <doctest/doctest.h>\nTEST_CASE(\"a\") { CHECK(true); }",
    "catch2.main": 'TEST_CASE("a") { REQUIRE(1 == 1); }',
    "google.mock.main": "TEST(A, B) { EXPECT_THAT(1, testing::Eq(1)); }",
    "google.test.main": "TEST(A, B) { EXPECT_EQ(1, 1); }",
}


def source(task):
    """The file extension and text of the package's program."""
    language, includes, statement = PROGRAMS[task]
    text = "".join(f"#include <{i}>\n" for i in includes)
    if statement is None:
        return language, text + _TESTS[task] + "\n"
    return language, text + "int main(void) {\n  " + statement + "\n  return 0;\n}\n"
