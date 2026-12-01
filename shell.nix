# A shell with what Jolt needs to build the packages (jolt.workspace): gcc,
# the builtin host programs cmake, ninja, make and meson, and the host
# programs of rules/hosts.rules (rm, sed, nm, python3).
#
#   jolt build zlib          # inside nix-shell or not
#
# nixpkgs is pinned to the commit that Jolt's own shell.nix uses.
let
  nixpkgs = builtins.fetchTarball {
    url = "https://github.com/NixOS/nixpkgs/archive/2786a2a72088ecf32aea5b3ec52099e6a7cff78f.tar.gz";
    sha256 = "0fm3lxj743j3ksdhs31lb2sn9bkix3kvam2qb4hc8ipr2yzmbxbz";
  };
  pkgs = import nixpkgs { };

  # The minimal Python with zlib linked in statically, so that its modules
  # link nothing but glibc and libgcc: a job's sandbox lets an interpreter
  # read its own libraries (host python3's dirs), but not those that the
  # full Python's modules load. It runs meson and the packages' code
  # generators.
  python = pkgs.python3Minimal.overrideAttrs (old: {
    buildInputs = old.buildInputs ++ [ (pkgs.zlib.override { shared = false; }) ];
  });

  # meson on that Python.
  meson = pkgs.runCommand "meson-${pkgs.meson.version}-python3-minimal" { } ''
    mkdir -p $out/bin $out/lib
    cp -r ${pkgs.meson}/lib/python3* $out/lib/
    chmod -R u+w $out/lib
    site=$(echo $out/lib/python3*/site-packages)
    cat > $out/bin/meson <<EOF
    #!${python}/bin/python3
    import sys
    sys.path.insert(0, "$site")
    from mesonbuild.mesonmain import main
    sys.exit(main())
    EOF
    chmod +x $out/bin/meson
  '';

  # Only the tools' programs go on PATH, so that their libraries and headers
  # stay out of the compiler's flags. nix-store reports the store paths of
  # the shell's toolchain: the build's environment is this shell's, dumped
  # with nix-shell --pure, so it comes from here rather than from the
  # machine.
  tools = pkgs.runCommand "joltpkgs-host-tools" { } ''
    mkdir -p $out/bin
    for p in ${pkgs.cmake} ${pkgs.ninja} ${pkgs.gnumake} ${meson}; do
      ln -s $p/bin/* $out/bin/
    done
    ln -s ${python}/bin/python3 $out/bin/
    ln -s ${pkgs.nix}/bin/nix-store $out/bin/
  '';
in
pkgs.mkShell {
  # gcc, and nm with the rest of binutils, come from the shell's stdenv, and
  # so would rm and sed; coreutils and gnused are named because the packages
  # use them.
  packages = [
    tools
    pkgs.coreutils
    pkgs.gnused
  ];
}
