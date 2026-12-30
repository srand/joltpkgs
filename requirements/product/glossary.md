# Glossary

<!-- Define each domain term once and use it consistently in requirements,
scenarios, code, and contracts. When two words could mean the same thing, pick
one and list the other as "not". -->

| Term | Meaning | Not to be confused with |
| --- | --- | --- |
| Package | One third-party project at one version, in `pkgs/<name>/` | A task: a package can have several |
| Recipe | The `jolt.build` file that describes a package's tasks | The package itself |
| Package task | A task that consumers can require, such as `zlib` or `protobuf.lib` | A source task |
| Source task | A task that downloads a package's source, such as `zlib.src`. Internal: it may be renamed or removed at any time | A package task |
| Tool | A program of a package that a build runs, such as `m4` | A library, which consumers link |
| Consumer | A developer whose Jolt workspace includes joltpkgs | The maintainer |
| Maintainer | Someone who adds, updates or patches recipes in joltpkgs | An upstream project's maintainers |
| Candidate | A package whose recipe is in the repository, but which isn't available | An available package |
| Available | Said of a package all of whose package tasks build and pass its test in every supported configuration | A package that has only been built |
| Revision | A commit of joltpkgs, and so a set of package versions tested together | A package's version |
| Supported configuration | A configuration the outcomes are promised for: `linux-amd64-gcc` | Every configuration in `jolt.workspace`, or of a consumer |
