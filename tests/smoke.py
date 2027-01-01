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
    "boost": (CXX, ["boost/asio.hpp"], "boost::asio::io_context c; if (c.run() != 0) return 1;"),
    "boost.atomic": (CXX, ["boost/atomic.hpp"],
        "struct S { long a, b, c; }; boost::atomic<S> s{S{1, 2, 3}}; if (s.load().c != 3) return 1;"),
    "boost.charconv": (CXX, ["boost/charconv.hpp"],
        "char b[32]; auto r = boost::charconv::to_chars(b, b + 32, 1.5); if (r.ptr == b) return 1;"),
    "boost.chrono": (CXX, ["boost/chrono.hpp"],
        "if (boost::chrono::steady_clock::now().time_since_epoch().count() == 0) return 1;"),
    "boost.cobalt": (CXX, ["boost/cobalt.hpp"],
        "(void)boost::cobalt::this_thread::has_executor();"),
    "boost.context": (CXX, ["boost/context/fiber.hpp"],
        "int n = 0; boost::context::fiber f{[&](boost::context::fiber&& c) { n = 1; return std::move(c); }}; f = std::move(f).resume(); if (n != 1) return 1;"),
    "boost.contract": (CXX, ["boost/contract.hpp"],
        "int n = 0; { boost::contract::check c = boost::contract::function().precondition([&] { n = 1; }); } if (n != 1) return 1;"),
    "boost.coroutine": (CXX, ["boost/coroutine/symmetric_coroutine.hpp"],
        "if (boost::coroutines::stack_traits::default_size() == 0) return 1;"),
    "boost.date_time": (CXX, ["boost/date_time/gregorian/gregorian.hpp"],
        "if (boost::gregorian::to_simple_string(boost::gregorian::date(2026, 1, 2)) != \"2026-Jan-02\") return 1;"),
    "boost.fiber": (CXX, ["boost/fiber/all.hpp"],
        "int n = 0; boost::fibers::fiber([&] { n = 1; }).join(); if (n != 1) return 1;"),
    "boost.fiber_numa": (CXX, ["boost/fiber/numa/topology.hpp"],
        "(void)boost::fibers::numa::topology();"),
    "boost.filesystem": (CXX, ["boost/filesystem.hpp"],
        "if (!boost::filesystem::exists(\"/\")) return 1;"),
    "boost.graph": (CXX, ["boost/graph/adjacency_list.hpp", "boost/graph/graphml.hpp", "sstream"],
        "boost::adjacency_list<> g; boost::dynamic_properties p(boost::ignore_other_properties); std::istringstream i(\"<graphml><graph edgedefault=\\\"directed\\\"><node id=\\\"a\\\"/></graph></graphml>\"); boost::read_graphml(i, g, p); if (num_vertices(g) != 1) return 1;"),
    "boost.iostreams": (CXX, ["boost/iostreams/device/back_inserter.hpp", "boost/iostreams/filter/bzip2.hpp", "boost/iostreams/filter/gzip.hpp", "boost/iostreams/filter/lzma.hpp", "boost/iostreams/filter/zstd.hpp", "boost/iostreams/filtering_stream.hpp"],
        "namespace io = boost::iostreams; std::string s; { io::filtering_ostream o; o.push(io::gzip_compressor()); o.push(io::bzip2_compressor()); o.push(io::lzma_compressor()); o.push(io::zstd_compressor()); o.push(io::back_inserter(s)); o << \"a\"; } if (s.empty()) return 1;"),
    "boost.json": (CXX, ["boost/json.hpp"],
        "if (boost::json::parse(\"[1.5]\").at(0).as_double() != 1.5) return 1;"),
    "boost.locale": (CXX, ["boost/locale.hpp"],
        "boost::locale::generator g; if (boost::locale::conv::utf_to_utf<char>(L\"a\") != \"a\") return 1; (void)g(\"C\");"),
    "boost.log": (CXX, ["boost/log/trivial.hpp"],
        "BOOST_LOG_TRIVIAL(info) << 1;"),
    "boost.log_setup": (CXX, ["boost/log/utility/setup/from_stream.hpp", "sstream"],
        "std::istringstream i(\"[Core]\\nDisableLogging=false\\n\"); boost::log::init_from_stream(i);"),
    "boost.nowide": (CXX, ["boost/nowide/iostream.hpp"],
        "boost::nowide::cout << \"a\\n\";"),
    "boost.process": (CXX, ["boost/process/v2/pid.hpp"],
        "if (boost::process::v2::current_pid() == 0) return 1;"),
    "boost.program_options": (CXX, ["boost/program_options.hpp"],
        "boost::program_options::options_description d(\"a\"); d.add_options()(\"b\", \"c\"); if (d.options().size() != 1) return 1;"),
    "boost.random": (CXX, ["boost/random/random_device.hpp"],
        "boost::random::random_device d; (void)d();"),
    "boost.serialization": (CXX, ["boost/archive/text_oarchive.hpp", "sstream"],
        "std::ostringstream o; { const int n = 1; boost::archive::text_oarchive a(o); a << n; } if (o.str().empty()) return 1;"),
    "boost.stacktrace_addr2line": (CXX, ["boost/stacktrace.hpp"],
        "if (boost::stacktrace::to_string(boost::stacktrace::stacktrace()).empty()) return 1;"),
    "boost.stacktrace_basic": (CXX, ["boost/stacktrace.hpp"],
        "if (boost::stacktrace::to_string(boost::stacktrace::stacktrace()).empty()) return 1;"),
    "boost.stacktrace_dump": (CXX, ["boost/stacktrace/safe_dump_to.hpp"],
        "char b[1024]; if (boost::stacktrace::safe_dump_to(b, sizeof b) == 0) return 1;"),
    "boost.stacktrace_from_exception": (CXX, ["boost/stacktrace/stacktrace.hpp", "stdexcept"],
        "try { throw std::runtime_error(\"a\"); } catch (...) { if (boost::stacktrace::stacktrace::from_current_exception().empty()) return 1; }"),
    "boost.stacktrace_noop": (CXX, ["boost/stacktrace.hpp"],
        "if (!boost::stacktrace::stacktrace().empty()) return 1;"),
    "boost.thread": (CXX, ["boost/thread.hpp"],
        "int n = 0; boost::thread([&] { n = 1; }).join(); if (n != 1) return 1;"),
    "boost.timer": (CXX, ["boost/timer/timer.hpp"],
        "boost::timer::cpu_timer t; if (t.format().empty()) return 1;"),
    "boost.type_erasure": (CXX, [], None),
    "boost.unit_test_framework": (CXX, [], None),
    "boost.url": (CXX, ["boost/url.hpp"],
        "if (boost::urls::parse_uri(\"http://a/b\").value().path() != \"/b\") return 1;"),
    "boost.wave": (CXX, ["boost/wave.hpp"],
        "if (boost::wave::get_token_name(boost::wave::T_IF).empty()) return 1;"),
    "boost.wserialization": (CXX, ["boost/archive/text_woarchive.hpp", "sstream"],
        "std::wostringstream o; { const int n = 1; boost::archive::text_woarchive a(o); a << n; } if (o.str().empty()) return 1;"),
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
    "fontconfig": (C, ["fontconfig/fontconfig.h"], "FcPattern* p = FcPatternCreate(); if (!p || FcGetVersion() < 1) return 1; FcPatternDestroy(p);"),
    "freetype": (C, ["ft2build.h", "freetype/freetype.h"], "FT_Library l; if (FT_Init_FreeType(&l)) return 1; FT_Done_FreeType(l);"),
    "gflags": (CXX, ["gflags/gflags.h"], 'gflags::SetVersionString("1"); if (!*gflags::VersionString()) return 1;'),
    "glog": (CXX, ["glog/logging.h"], 'google::InitGoogleLogging("a"); LOG(INFO) << 1;'),
    "gmp": (C, ["gmp.h"], "mpz_t z; mpz_init_set_ui(z, 7); if (mpz_cmp_ui(z, 7)) return 1; mpz_clear(z);"),
    "google.benchmark": (CXX, ["benchmark/benchmark.h"], "benchmark::Shutdown();"),
    "google.mock.main": (CXX, ["gmock/gmock.h"], None),
    "google.test.main": (CXX, ["gtest/gtest.h"], None),
    "grpc.c": (C, ["grpc/grpc.h"], "grpc_init(); if (!grpc_version_string()) return 1; grpc_shutdown();"),
    "grpc.cpp": (CXX, ["grpcpp/grpcpp.h", "grpcpp/ext/proto_server_reflection_plugin.h"],
                 "grpc::reflection::InitProtoReflectionServerBuilderPlugin(); "
                 'auto c = grpc::CreateChannel("localhost:1", grpc::InsecureChannelCredentials()); if (!c || grpc::Version().empty()) return 1;'),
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
    "libarchive": (C, ["archive.h"],
                   "struct archive* a = archive_read_new(); if (archive_read_support_filter_all(a) != ARCHIVE_OK) return 1; "
                   "if (archive_read_support_format_all(a) != ARCHIVE_OK || !archive_bzlib_version() || !archive_libzstd_version()) return 1; "
                   "archive_read_free(a);"),
    "libexpat": (C, ["expat.h"], "XML_Parser p = XML_ParserCreate(0); if (!p) return 1; XML_ParserFree(p);"),
    "libevent": (C, ["event2/event.h", "event2/thread.h", "event2/bufferevent_ssl.h"],
                 "if (evthread_use_pthreads()) return 1; struct event_base* b = event_base_new(); if (!b) return 1; "
                 "event_base_free(b); (void)bufferevent_openssl_socket_new;"),
    "libfastjson": (C, ["libfastjson/json.h"], 'struct fjson_object* o = fjson_tokener_parse("[1.5]"); if (!o) return 1; fjson_object_put(o);'),
    "libffi": (C, ["ffi.h"], "ffi_cif c; if (ffi_prep_cif(&c, FFI_DEFAULT_ABI, 0, &ffi_type_void, 0)) return 1;"),
    "libglvnd": (C, ["EGL/egl.h", "GL/gl.h", "GLES2/gl2.h"], "extern void* glXGetCurrentContext(void); (void)glGetString; if (glXGetCurrentContext()) return 1; if (!eglQueryString(EGL_NO_DISPLAY, EGL_VERSION) && eglGetError() == EGL_NOT_INITIALIZED) return 1;"),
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
    "libxkbcommon": (C, ["xkbcommon/xkbcommon.h", "xkbcommon/xkbcommon-x11.h"], "struct xkb_context* c = xkb_context_new(XKB_CONTEXT_NO_DEFAULT_INCLUDES | XKB_CONTEXT_NO_ENVIRONMENT_NAMES); if (!c) return 1; xkb_context_unref(c); (void)xkb_x11_keymap_new_from_device;"),
    "libxml2": (C, ["libxml/parser.h"], 'xmlDocPtr d = xmlReadMemory("<a/>", 4, 0, 0, 0); if (!d) return 1; xmlFreeDoc(d);'),
    "libxslt": (C, ["libxslt/xslt.h", "libexslt/exslt.h"], "xsltInit(); exsltRegisterAll(); xsltCleanupGlobals();"),
    "libyajl": (C, ["yajl/yajl_parse.h"], "yajl_callbacks c = {0}; yajl_handle h = yajl_alloc(&c, 0, 0); if (!h) return 1; yajl_free(h);"),
    "libyaml": (C, ["yaml.h"], "yaml_parser_t p; if (!yaml_parser_initialize(&p)) return 1; yaml_parser_delete(&p);"),
    "llvm": (CXX, ["llvm/IR/IRBuilder.h", "llvm/IR/LLVMContext.h", "llvm/IR/Module.h", "llvm/IR/Verifier.h", "llvm/MC/TargetRegistry.h",
                   "llvm/Support/TargetSelect.h", "llvm/TargetParser/Triple.h"],
             'llvm::InitializeAllTargetInfos(); llvm::InitializeAllTargets(); llvm::InitializeAllTargetMCs(); std::string e; '
             'if (!llvm::TargetRegistry::lookupTarget(llvm::Triple("aarch64-linux-gnu"), e)) return 1; '
             'llvm::LLVMContext c; llvm::Module m("a", c); llvm::IRBuilder<> b(c); '
             'auto* f = llvm::Function::Create(llvm::FunctionType::get(b.getInt32Ty(), false), llvm::Function::ExternalLinkage, "f", m); '
             'b.SetInsertPoint(llvm::BasicBlock::Create(c, "", f)); b.CreateRet(b.getInt32(1)); if (llvm::verifyModule(m)) return 1;'),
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
    "qt.concurrent": (CXX, ["QtConcurrent"], "if (QtConcurrent::run([] { return 1; }).result() != 1) return 1;"),
    "qt.core": (CXX, ["QCoreApplication"], "int c = 1; char a[] = \"a\"; char* v[] = {a, nullptr}; QCoreApplication app(c, v); if (QCoreApplication::arguments().size() != 1) return 1;"),
    "qt.dbus": (CXX, ["QDBusMessage"], "if (QDBusMessage::createSignal(\"/a\", \"a.b\", \"c\").member() != \"c\") return 1;"),
    "qt.gui": (CXX, ["QImage"], "QImage i(2, 2, QImage::Format_RGB32); i.fill(Qt::red); if (i.pixelColor(1, 1) != QColor(Qt::red)) return 1;"),
    "qt.network": (CXX, ["QHostAddress"], "if (!QHostAddress(\"127.0.0.1\").isLoopback()) return 1;"),
    "qt.opengl": (CXX, ["QOpenGLFramebufferObjectFormat"], "QOpenGLFramebufferObjectFormat f; f.setSamples(4); if (f.samples() != 4) return 1;"),
    "qt.opengl_widgets": (CXX, ["QOpenGLWidget"], "if (QOpenGLWidget::staticMetaObject.className() != QByteArray(\"QOpenGLWidget\")) return 1;"),
    "qt.print_support": (CXX, ["QPrintDialog"], "if (QPrintDialog::staticMetaObject.className() != QByteArray(\"QPrintDialog\")) return 1;"),
    "qt.sql": (CXX, ["QSqlField"], "if (QSqlField(\"a\").name() != \"a\") return 1;"),
    "qt.test": (CXX, ["QTest"], "if (!QTest::qWaitFor([] { return true; })) return 1;"),
    "qt.wayland_client": (CXX, ["QtWaylandClient/QWaylandClientExtension"], "if (QWaylandClientExtension::staticMetaObject.className() != QByteArray(\"QWaylandClientExtension\")) return 1;"),
    "qt.widgets": (CXX, ["QWidget"], "if (QWidget::staticMetaObject.className() != QByteArray(\"QWidget\")) return 1;"),
    "qt.xml": (CXX, ["QDomDocument"], "QDomDocument d; if (!d.setContent(QString(\"<a/>\"))) return 1;"),
    "rapidjson": (CXX, ["rapidjson/document.h"], 'rapidjson::Document d; d.Parse("[1]"); if (!d.IsArray()) return 1;'),
    "re2": (CXX, ["re2/re2.h"], 'if (!RE2::FullMatch("aa", "a+")) return 1;'),
    "readline": (C, ["stdio.h", "readline/readline.h", "readline/history.h"], "using_history(); if (!rl_library_version) return 1; (void)readline;"),
    "simdjson": (CXX, ["simdjson.h"], 'simdjson::dom::parser p; if (p.parse("[1]", 3).error()) return 1;'),
    "spdlog": (CXX, ["spdlog/spdlog.h"], 'spdlog::info("{}", 1);'),
    "sqlite": (C, ["sqlite3.h"], 'sqlite3* d; if (sqlite3_open(":memory:", &d)) return 1; sqlite3_close(d);'),
    "tomlplusplus": (CXX, ["toml++/toml.hpp"], 'if (toml::parse("a = 1").size() != 1) return 1;'),
    "vulkan_headers": (C, ["vulkan/vulkan.h"], "VkApplicationInfo i; (void)i;"),
    "wayland": (C, ["wayland-client.h", "wayland-cursor.h", "wayland-server.h"], "struct wl_display* d = wl_display_create(); if (!d) return 1; wl_display_destroy(d); (void)wl_cursor_theme_load; (void)wl_display_connect;"),
    "wolfssl": (C, ["wolfssl/options.h", "wolfssl/ssl.h"], "if (wolfSSL_Init() != WOLFSSL_SUCCESS) return 1; wolfSSL_Cleanup();"),
    "xerces_c": (CXX, ["xercesc/util/PlatformUtils.hpp"], "xercesc::XMLPlatformUtils::Initialize(); xercesc::XMLPlatformUtils::Terminate();"),
    "xorg.libice": (C, ["X11/ICE/ICElib.h"], "(void)IceConnectionNumber; IceSetIOErrorHandler(0);"),
    "xorg.libsm": (C, ["X11/SM/SMlib.h"], "(void)SmcOpenConnection; SmcSetErrorHandler(0);"),
    "xorg.libx11": (C, ["X11/Xlib.h", "X11/Xlib-xcb.h"], "if (XStringToKeysym(\"a\") != 0x61) return 1; (void)XGetXCBConnection;"),
    "xorg.libxau": (C, ["X11/Xauth.h"], "(void)XauReadAuth; XauDisposeAuth(0);"),
    "xorg.libxcb": (C, ["xcb/xcb.h", "xcb/randr.h"], "int s; xcb_connection_t* c = xcb_connect(\"none\", &s); if (!xcb_connection_has_error(c)) return 1; xcb_disconnect(c); (void)xcb_randr_query_version;"),
    "xorg.libxdmcp": (C, ["X11/Xmd.h", "X11/Xdmcp.h"], "ARRAY8 a; if (!XdmcpAllocARRAY8(&a, 4)) return 1; XdmcpDisposeARRAY8(&a);"),
    "xorg.libxext": (C, ["X11/Xlib.h", "X11/extensions/Xext.h"], "XSetExtensionErrorHandler(0);"),
    "xorg.libxfixes": (C, ["X11/extensions/Xfixes.h"], "if (XFixesVersion() < 1) return 1;"),
    "xorg.libxi": (C, ["X11/extensions/XInput2.h"], "(void)XIQueryVersion; XIFreeDeviceInfo(0);"),
    "xorg.libxrandr": (C, ["X11/extensions/Xrandr.h"], "XRRScreenResources* (*f)(Display*, Window) = XRRGetScreenResources; if (!f) return 1;"),
    "xorg.libxrender": (C, ["X11/extensions/Xrender.h"], "Status (*f)(Display*, int*, int*) = XRenderQueryVersion; if (!f) return 1;"),
    "xorg.xcb_keysyms": (C, ["xcb/xcb_keysyms.h"], "xcb_key_symbols_t* (*f)(xcb_connection_t*) = xcb_key_symbols_alloc; if (!f) return 1;"),
    "xorg.xcb_util": (C, ["xcb/xcb_event.h"], "if (!xcb_event_get_label(2)) return 1;"),
    "xorg.xcb_util_cursor": (C, ["xcb/xcb_cursor.h"], "int (*f)(xcb_connection_t*, xcb_screen_t*, xcb_cursor_context_t**) = xcb_cursor_context_new; if (!f) return 1;"),
    "xorg.xcb_util_image": (C, ["xcb/xcb_image.h"], "xcb_image_destroy(xcb_image_create(8, 8, XCB_IMAGE_FORMAT_Z_PIXMAP, 32, 24, 32, 32, XCB_IMAGE_ORDER_LSB_FIRST, XCB_IMAGE_ORDER_LSB_FIRST, 0, ~0u, 0));"),
    "xorg.xcb_util_renderutil": (C, ["xcb/xcb_renderutil.h"], "int (*f)(xcb_connection_t*) = xcb_render_util_disconnect; if (!f) return 1;"),
    "xorg.xcb_util_wm": (C, ["xcb/xcb_ewmh.h", "xcb/xcb_icccm.h"], "xcb_size_hints_t h = {0}; xcb_icccm_size_hints_set_position(&h, 1, 0, 0); (void)xcb_ewmh_init_atoms;"),
    "xorg.xorgproto": (C, ["X11/X.h"], "Window w = 0; (void)w;"),
    "xz": (C, ["lzma.h"], "if (!lzma_version_number()) return 1;"),
    "yaml_cpp": (CXX, ["yaml-cpp/yaml.h"], 'if (YAML::Load("[1]").size() != 1) return 1;'),
    "virtual.zlib": (C, ["zlib.h"], "if (!zlibVersion()) return 1;"),
    "zlib": (C, ["zlib.h"], "if (!zlibVersion()) return 1;"),
    "zlib_ng": (C, ["zlib-ng.h"], "if (!zlibng_version()) return 1;"),
    "zstd": (C, ["zstd.h"], "if (!ZSTD_versionNumber()) return 1;"),
}

# Packages that need more than a program: pybind11's headers include Python's,
# and nothing in joltpkgs provides those. The libraries of qt are tasks of their
# own, and programs load qt.plugins. The rest hold files that the builds of other
# packages read.
WITHOUT_PROGRAM = {"pybind11", "qt", "qt.build", "qt.plugins", "wayland_protocols", "xorg.xcb_proto", "xorg.xtrans"}

_TESTS = {
    "boost.type_erasure": """\
#include <boost/mpl/vector.hpp>
#include <boost/type_erasure/any.hpp>
#include <boost/type_erasure/any_cast.hpp>
#include <boost/type_erasure/builtin.hpp>
#include <boost/type_erasure/dynamic_any_cast.hpp>
#include <boost/type_erasure/register_binding.hpp>
namespace te = boost::type_erasure;
using Copy = boost::mpl::vector<te::copy_constructible<>, te::typeid_<>, te::relaxed>;
int main() {
  te::register_binding<Copy, int>();
  te::any<Copy> a(1);
  return te::any_cast<int>(a) != 1;
}""",
    "boost.unit_test_framework": """\
#define BOOST_TEST_MODULE a
#include <boost/test/unit_test.hpp>
BOOST_AUTO_TEST_CASE(a) { BOOST_TEST(1 == 1); }""",
    "doctest": "#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN\n#include <doctest/doctest.h>\nTEST_CASE(\"a\") { CHECK(true); }",
    "catch2.main": 'TEST_CASE("a") { REQUIRE(1 == 1); }',
    "google.mock.main": "TEST(A, B) { EXPECT_THAT(1, testing::Eq(1)); }",
    "google.test.main": "TEST(A, B) { EXPECT_EQ(1, 1); }",
}


def source(task, tls=False):
    """The file extension and text of the package's program."""
    language, includes, statement = WITH_TLS[task][1] if tls else PROGRAMS[task]
    text = "".join(f"#include <{i}>\n" for i in includes)
    if statement is None:
        return language, text + _TESTS[task] + "\n"
    return language, text + "int main(void) {\n  " + statement + "\n  return 0;\n}\n"

# How a project finds each package: the names for find_package and the targets
# that it links, static and shared, as the package's or CMake's documentation
# gives them, or None; and its pkg-config modules, which Meson looks for.
FINDS = {
    "abseil": ("absl", "absl::strings absl::flat_hash_map", None, "absl_strings absl_flat_hash_map"),
    "alsa_lib": ("ALSA", "ALSA::ALSA", None, "alsa"),
    "blake3": ("BLAKE3", "BLAKE3::blake3", None, "libblake3"),
    # Boost has no pkg-config files, and Meson's own finder isn't given its place.
    "boost": ("Boost", "Boost::headers", None, ""),
    "boost.atomic": ("Boost COMPONENTS atomic", "Boost::atomic", None, ""),
    "boost.charconv": ("Boost COMPONENTS charconv", "Boost::charconv", None, ""),
    "boost.chrono": ("Boost COMPONENTS chrono", "Boost::chrono", None, ""),
    "boost.cobalt": ("Boost COMPONENTS cobalt", "Boost::cobalt", None, ""),
    "boost.context": ("Boost COMPONENTS context", "Boost::context", None, ""),
    "boost.contract": ("Boost COMPONENTS contract", "Boost::contract", None, ""),
    "boost.coroutine": ("Boost COMPONENTS coroutine", "Boost::coroutine", None, ""),
    "boost.date_time": ("Boost COMPONENTS date_time", "Boost::date_time", None, ""),
    "boost.fiber": ("Boost COMPONENTS fiber", "Boost::fiber", None, ""),
    "boost.fiber_numa": ("Boost COMPONENTS fiber_numa", "Boost::fiber_numa", None, ""),
    "boost.filesystem": ("Boost COMPONENTS filesystem", "Boost::filesystem", None, ""),
    "boost.graph": ("Boost COMPONENTS graph", "Boost::graph", None, ""),
    "boost.iostreams": ("Boost COMPONENTS iostreams", "Boost::iostreams", None, ""),
    "boost.json": ("Boost COMPONENTS json", "Boost::json", None, ""),
    "boost.locale": ("Boost COMPONENTS locale", "Boost::locale", None, ""),
    "boost.log": ("Boost COMPONENTS log", "Boost::log", None, ""),
    "boost.log_setup": ("Boost COMPONENTS log_setup", "Boost::log_setup", None, ""),
    "boost.nowide": ("Boost COMPONENTS nowide", "Boost::nowide", None, ""),
    "boost.process": ("Boost COMPONENTS process", "Boost::process", None, ""),
    "boost.program_options": ("Boost COMPONENTS program_options", "Boost::program_options", None, ""),
    "boost.random": ("Boost COMPONENTS random", "Boost::random", None, ""),
    "boost.serialization": ("Boost COMPONENTS serialization", "Boost::serialization", None, ""),
    "boost.stacktrace_addr2line": ("Boost COMPONENTS stacktrace_addr2line", "Boost::stacktrace_addr2line", None, ""),
    "boost.stacktrace_basic": ("Boost COMPONENTS stacktrace_basic", "Boost::stacktrace_basic", None, ""),
    "boost.stacktrace_dump": ("Boost COMPONENTS stacktrace_dump", "Boost::stacktrace_dump", None, ""),
    "boost.stacktrace_from_exception": ("Boost COMPONENTS stacktrace_from_exception", "Boost::stacktrace_from_exception", None, ""),
    "boost.stacktrace_noop": ("Boost COMPONENTS stacktrace_noop", "Boost::stacktrace_noop", None, ""),
    "boost.thread": ("Boost COMPONENTS thread", "Boost::thread", None, ""),
    "boost.timer": ("Boost COMPONENTS timer", "Boost::timer", None, ""),
    "boost.type_erasure": ("Boost COMPONENTS type_erasure", "Boost::type_erasure", None, ""),
    "boost.unit_test_framework": ("Boost COMPONENTS unit_test_framework", "Boost::unit_test_framework", None, ""),
    "boost.url": ("Boost COMPONENTS url", "Boost::url", None, ""),
    "boost.wave": ("Boost COMPONENTS wave", "Boost::wave", None, ""),
    "boost.wserialization": ("Boost COMPONENTS serialization wserialization", "Boost::wserialization", None, ""),
    "brotli": (None, None, None, "libbrotlienc libbrotlidec"),
    "bzip2": ("BZip2", "BZip2::BZip2", None, "bzip2"),
    "c_ares": ("c-ares", "c-ares::cares", None, "libcares"),
    "capnproto": ("CapnProto", "CapnProto::capnp", None, "capnp"),
    "catch2.main": ("Catch2", "Catch2::Catch2WithMain", None, "catch2-with-main"),
    "cjson": ("cJSON", "cjson", None, "libcjson"),
    "cli11": ("CLI11", "CLI11::CLI11", None, "CLI11"),
    "curl": ("CURL", "CURL::libcurl", None, "libcurl"),
    "cxxopts": ("cxxopts", "cxxopts::cxxopts", None, "cxxopts"),
    "dbus": ("DBus1", "dbus-1", None, "dbus-1"),
    "doctest": ("doctest", "doctest::doctest", None, "doctest"),
    "double_conversion": ("double-conversion", "double-conversion::double-conversion", None, "double-conversion"),
    "eigen": ("Eigen3", "Eigen3::Eigen", None, "eigen3"),
    "fastfloat": ("FastFloat", "FastFloat::fast_float", None, ""),
    "flatbuffers": ("flatbuffers", "flatbuffers::flatbuffers", "flatbuffers::flatbuffers_shared", "flatbuffers"),
    "fmt": ("fmt", "fmt::fmt", None, "fmt"),
    "fontconfig": ("Fontconfig", "Fontconfig::Fontconfig", None, "fontconfig"),
    "freetype": ("freetype CONFIG", "Freetype::Freetype", None, "freetype2"),
    "gflags": ("gflags", "gflags", None, "gflags"),
    "glog": ("glog", "glog::glog", None, ""),
    "gmp": (None, None, None, "gmp"),
    "google.benchmark": ("benchmark", "benchmark::benchmark", None, "benchmark"),
    "google.mock.main": ("GTest", "GTest::gmock_main", None, "gmock_main"),
    "google.test.main": ("GTest", "GTest::gtest_main", None, "gtest_main"),
    # Another task of the same install as grpc.cpp.
    "grpc.c": (None, None, None, ""),
    "grpc.cpp": ("gRPC", "gRPC::grpc++_reflection gRPC::grpc++", None, "grpc++"),
    "harfbuzz": ("harfbuzz; freetype CONFIG", "harfbuzz::harfbuzz Freetype::Freetype", None, "harfbuzz freetype2"),
    "hdf5": ("hdf5", "hdf5_hl-static hdf5-static", "hdf5_hl-shared hdf5-shared", "hdf5_hl hdf5"),
    "hiredis": ("hiredis", "hiredis::hiredis", None, "hiredis"),
    "inja": ("inja", "pantor::inja", None, ""),
    "json_c": ("json-c", "json-c::json-c", None, "json-c"),
    "jsoncpp": ("jsoncpp", "JsonCpp::JsonCpp", None, "jsoncpp"),
    "lcms2": (None, None, None, "lcms2"),
    "libdrm": (None, None, None, "libdrm"),
    "libedit": (None, None, None, "libedit"),
    "libarchive": ("LibArchive", "LibArchive::LibArchive", None, "libarchive"),
    "libexpat": ("EXPAT", "EXPAT::EXPAT", None, "expat"),
    "libevent": ("Libevent", "libevent::openssl libevent::pthreads libevent::core", None, "libevent_openssl libevent_pthreads libevent"),
    "libfastjson": (None, None, None, "libfastjson"),
    "libffi": (None, None, None, "libffi"),
    "libglvnd": ("OpenGL COMPONENTS OpenGL EGL GLX GLES2", "OpenGL::OpenGL OpenGL::EGL OpenGL::GLX OpenGL::GLES2", None, "egl gl glx glesv2"),
    "libgpiod": (None, None, None, "libgpiod libgpiodcxx"),
    "libjpeg_turbo": ("libjpeg-turbo", "libjpeg-turbo::jpeg-static libjpeg-turbo::turbojpeg-static",
                      "libjpeg-turbo::jpeg libjpeg-turbo::turbojpeg", "libjpeg libturbojpeg"),
    "libmodbus": (None, None, None, "libmodbus"),
    "libogg": ("Ogg", "Ogg::ogg", None, "ogg"),
    "libpciaccess": (None, None, None, "pciaccess"),
    "libpng": ("PNG", "PNG::PNG", None, "libpng"),
    "libseccomp": (None, None, None, "libseccomp"),
    "libsocketcan": (None, None, None, "libsocketcan"),
    "libsodium": (None, None, None, "libsodium"),
    "libtiff": ("tiff CONFIG", "TIFF::tiff", None, "libtiff-4"),
    "libunwind": (None, None, None, "libunwind-generic"),
    "libuv": ("libuv", "libuv::uv_a", "libuv::uv", "libuv-static|libuv"),
    "libva": (None, None, None, "libva libva-drm"),
    "libvorbis": ("Vorbis", "Vorbis::vorbis Vorbis::vorbisenc Vorbis::vorbisfile", None, "vorbis vorbisenc vorbisfile"),
    "libwebp": ("WebP", "WebP::webp WebP::libwebpmux WebP::webpdemux", None, "libwebp libwebpmux libwebpdemux"),
    "libxkbcommon": (None, None, None, "xkbcommon xkbcommon-x11"),
    "libxml2": ("libxml2 CONFIG", "LibXml2::LibXml2", None, "libxml-2.0"),
    "libxslt": ("libxslt CONFIG", "LibXslt::LibExslt LibXslt::LibXslt", None, "libexslt libxslt"),
    "libyajl": (None, None, None, "yajl"),
    "libyaml": (None, None, None, "yaml-0.1"),
    "llvm": ("LLVM CONFIG", "${LLVM_AVAILABLE_LIBS}", "LLVM", ""),
    "lz4": ("lz4", "lz4::lz4", None, "liblz4"),
    "magic_enum": ("magic_enum", "magic_enum::magic_enum", None, "magic_enum"),
    "mbedtls": ("MbedTLS", "MbedTLS::mbedtls MbedTLS::tfpsacrypto", None, "mbedtls mbedcrypto"),
    "mpc": (None, None, None, "mpc"),
    "mpfr": (None, None, None, "mpfr"),
    "ncurses": (None, None, None, "panel form menu ncurses"),
    "ng_log": ("ng-log", "ng-log::ng-log", None, ""),
    "nghttp2": ("nghttp2", "nghttp2::nghttp2_static", "nghttp2::nghttp2", "libnghttp2"),
    "nlohmann.json": ("nlohmann_json", "nlohmann_json::nlohmann_json", None, "nlohmann_json"),
    "nng": ("nng", "nng::nng", None, ""),
    "numactl": (None, None, None, "numa"),
    "onetbb": ("TBB", "TBB::tbb", None, "tbb"),
    "openjpeg": ("OpenJPEG", "openjp2", None, "libopenjp2"),
    "openssl": ("OpenSSL", "OpenSSL::SSL OpenSSL::Crypto", None, "openssl"),
    "pcre2": ("pcre2", "pcre2::pcre2-posix-static", "pcre2::pcre2-posix-shared", "libpcre2-posix"),
    "protobuf.lib": ("protobuf", "protobuf::libprotobuf", None, "protobuf"),
    "protobuf.lib_compiler": ("protobuf", "protobuf::libprotoc protobuf::libprotobuf", None, ""),
    "protobuf.lib_lite": ("protobuf", "protobuf::libprotobuf-lite", None, "protobuf-lite"),
    "protobuf_c": ("protobuf-c", "protobuf-c::protobuf-c", None, "libprotobuf-c"),
    "pugixml": ("pugixml", "pugixml::pugixml", None, "pugixml"),
    "qt.concurrent": ("Qt6 COMPONENTS Concurrent", "Qt6::Concurrent", None, "Qt6Concurrent"),
    "qt.core": ("Qt6 COMPONENTS Core", "Qt6::Core", None, "Qt6Core"),
    "qt.dbus": ("Qt6 COMPONENTS DBus", "Qt6::DBus", None, "Qt6DBus"),
    "qt.gui": ("Qt6 COMPONENTS Gui", "Qt6::Gui", None, "Qt6Gui"),
    "qt.network": ("Qt6 COMPONENTS Network", "Qt6::Network", None, "Qt6Network"),
    "qt.opengl": ("Qt6 COMPONENTS OpenGL", "Qt6::OpenGL", None, "Qt6OpenGL gl"),
    "qt.opengl_widgets": ("Qt6 COMPONENTS OpenGLWidgets", "Qt6::OpenGLWidgets", None, "Qt6OpenGLWidgets gl"),
    "qt.print_support": ("Qt6 COMPONENTS PrintSupport", "Qt6::PrintSupport", None, "Qt6PrintSupport"),
    "qt.sql": ("Qt6 COMPONENTS Sql", "Qt6::Sql", None, "Qt6Sql"),
    "qt.test": ("Qt6 COMPONENTS Test", "Qt6::Test", None, "Qt6Test"),
    "qt.wayland_client": ("Qt6 COMPONENTS WaylandClient", "Qt6::WaylandClient", None, "Qt6WaylandClient"),
    "qt.widgets": ("Qt6 COMPONENTS Widgets", "Qt6::Widgets", None, "Qt6Widgets"),
    "qt.xml": ("Qt6 COMPONENTS Xml", "Qt6::Xml", None, "Qt6Xml"),
    "rapidjson": ("RapidJSON", "RapidJSON", None, "RapidJSON"),
    "re2": ("re2", "re2::re2", None, "re2"),
    "readline": (None, None, None, "readline"),
    "simdjson": ("simdjson", "simdjson::simdjson", None, "simdjson"),
    "spdlog": ("spdlog", "spdlog::spdlog", None, "spdlog"),
    "sqlite": ("SQLite3", "SQLite::SQLite3", None, "sqlite3"),
    "tomlplusplus": ("tomlplusplus", "tomlplusplus::tomlplusplus", None, "tomlplusplus"),
    "virtual.zlib": ("ZLIB", "ZLIB::ZLIB", None, "zlib"),
    "vulkan_headers": ("VulkanHeaders", "Vulkan::Headers", None, ""),
    "wayland": (None, None, None, "wayland-client wayland-cursor wayland-server"),
    "wolfssl": ("wolfssl", "wolfssl::wolfssl", None, "wolfssl"),
    "xerces_c": ("XercesC", "XercesC::XercesC", None, "xerces-c"),
    "xorg.libice": (None, None, None, "ice"),
    "xorg.libsm": (None, None, None, "sm"),
    "xorg.libx11": ("X11", "X11::X11 X11::X11_xcb", None, "x11 x11-xcb"),
    "xorg.libxau": (None, None, None, "xau"),
    "xorg.libxcb": (None, None, None, "xcb xcb-randr"),
    "xorg.libxdmcp": (None, None, None, "xdmcp"),
    "xorg.libxext": (None, None, None, "xext"),
    "xorg.libxfixes": (None, None, None, "xfixes"),
    "xorg.libxi": (None, None, None, "xi"),
    "xorg.libxrandr": (None, None, None, "xrandr"),
    "xorg.libxrender": (None, None, None, "xrender"),
    "xorg.xcb_keysyms": (None, None, None, "xcb-keysyms"),
    "xorg.xcb_util": (None, None, None, "xcb-event"),
    "xorg.xcb_util_cursor": (None, None, None, "xcb-cursor"),
    "xorg.xcb_util_image": (None, None, None, "xcb-image"),
    "xorg.xcb_util_renderutil": (None, None, None, "xcb-renderutil"),
    "xorg.xcb_util_wm": (None, None, None, "xcb-ewmh xcb-icccm"),
    "xorg.xorgproto": (None, None, None, "xproto"),
    "xz": ("LibLZMA", "LibLZMA::LibLZMA", None, "liblzma"),
    "yaml_cpp": ("yaml-cpp", "yaml-cpp::yaml-cpp", None, "yaml-cpp"),
    "zlib": ("ZLIB", "ZLIB::ZLIB", None, "zlib"),
    "zlib_ng": ("zlib-ng", "zlib-ng::zlib", None, "zlib-ng"),
    "zstd": ("zstd", "zstd::libzstd", None, "libzstd"),
}

# What a program that finds the package by pkg-config writes otherwise: a header
# that is found under another name, or a library that has no module.
_WITH_PKG_CONFIG = {
    "grpc.cpp": ("grpc::reflection::InitProtoReflectionServerBuilderPlugin(); ", ""),
    "libfastjson": ("libfastjson/json.h", "json.h"),
    "libyajl": ("yajl/yajl_parse.h", "yajl_parse.h"),
}

# Packages in one form, the shared one.
_SHARED_ONLY = {"dbus", "libglvnd", "libva"}

# Found by CMake's own finder, which doesn't know what a static library needs,
# with no CMake files of the package's: static, a project has to add -lm.
_FINDER_WITHOUT_STATIC = {"fontconfig", "libarchive", "sqlite", "xorg.libx11"}

# What a CMake project needs beside a package's targets.
_CMAKE_LINES = {"llvm": "include_directories(${LLVM_INCLUDE_DIRS})\n"}

# Installs nothing that a project of another build system looks for.
FOUND_BY_NOTHING = {"cista"}


# The packages whose support for TLS is a parameter: the parameter, the program
# and how a project finds the package then, as in PROGRAMS and FINDS.
WITH_TLS = {
    "capnproto": ("ssl", (CXX, ["kj/async-io.h", "kj/compat/tls.h"], "auto io = kj::setupAsyncIo(); kj::TlsContext tls; (void)io;"),
                  ("CapnProto", "CapnProto::kj-tls", None, "kj-tls")),
    "hiredis": ("ssl", (C, ["hiredis/hiredis.h", "hiredis/hiredis_ssl.h"],
                        "redisInitOpenSSL(); redisSSLContext* c = redisCreateSSLContext(0, 0, 0, 0, 0, 0); if (!c) return 1; redisFreeSSLContext(c);"),
                ("hiredis; hiredis_ssl", "hiredis::hiredis_ssl hiredis::hiredis", None, "hiredis_ssl")),
    "nng": ("tls", (C, ["nng/nng.h"],
                    "if (nng_init(0)) return 1; nng_tls_config* c; if (nng_tls_config_alloc(&c, NNG_TLS_MODE_CLIENT)) return 2; "
                    "nng_tls_config_free(c); if (!nng_tls_engine_name()[0]) return 3; nng_fini();"),
            ("nng", "nng::nng", None, "")),
}


def projects(task, shared, tls=False):
    """The projects that find and link a package: {rule: {file: text}}."""
    language, program = source(task, tls)
    lang, main = ("C", "main.c") if language == "c" else ("CXX", "main.cpp")
    package, static_targets, shared_targets, modules = WITH_TLS[task][2] if tls else FINDS[task]
    out = {}
    if package and (shared or task not in _FINDER_WITHOUT_STATIC):
        targets = shared_targets if shared and shared_targets else static_targets
        find = "".join(f"find_package({p.strip()} REQUIRED)\n" for p in package.split(";"))
        out["cmake"] = {
            main: program,
            "CMakeLists.txt": f"cmake_minimum_required(VERSION 3.20)\nproject(app {lang})\nset(CMAKE_CXX_STANDARD 20)\n"
            f"{find}{_CMAKE_LINES.get(task, '')}add_executable(app {main})\ntarget_link_libraries(app {targets})\ninstall(TARGETS app)\n",
        }
    if modules:
        modules = modules.split("|")[-1 if shared else 0].split()
        # A static library's own dependencies are only asked for with static.
        static = "" if shared or task in _SHARED_ONLY else ", static: true"
        found = ", ".join(f"dependency('{m}'{static})" for m in modules)
        out["meson"] = {
            main: program.replace(*_WITH_PKG_CONFIG.get(task, ("", ""))),
            "meson.build": f"project('app', '{'c' if lang == 'C' else 'cpp'}', default_options: ['cpp_std=c++20'])\n"
            f"executable('app', '{main}', dependencies: [{found}], install: true)\n",
        }
    return out
