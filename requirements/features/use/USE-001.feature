@USE-001
Feature: Including joltpkgs
  As a package consumer
  I want to add joltpkgs to my workspace with one line
  So that I can use its packages in my own builds

  @USE-001-S01
  Scenario: The first package in a workspace
    Given a workspace with one configuration, linux-amd64-gcc
    And joltpkgs is in the directory third_party/joltpkgs
    When the consumer adds include = ["third_party/joltpkgs"] to jolt.workspace
    And requires "fmt" in the task of a C++ program that uses it
    Then building the task succeeds

  @USE-001-S02
  Scenario: A pinned revision
    Given jolt.workspace includes the archive of a joltpkgs revision by its URL and SHA-256
    When the consumer builds "zlib"
    Then jolt builds the zlib of that revision

  @USE-001-S03
  Scenario: A missing host program
    Given nasm isn't on PATH
    And an empty cache
    When the consumer builds "libjpeg_turbo"
    Then the build fails with an error that names "nasm"

  @USE-001-S04
  Scenario: A task with the name of a package
    Given the consumer's workspace has a task "zlib"
    And it includes joltpkgs with the namespace "pkgs"
    When the consumer builds a task that requires "pkgs.zlib"
    Then the task is built with the zlib of joltpkgs

  @USE-001-S05
  Scenario: A name clash without a namespace
    Given the consumer's workspace has a task "zlib"
    And it includes joltpkgs without a namespace
    When the consumer builds any task
    Then the build fails with an error that names both definitions of "zlib"

  @USE-001-S06
  Scenario: A recipe needs a program that the README doesn't list
    Given the maintainer adds "use host.python3" to a package's recipe
    And README.md doesn't list python3 for that package
    When the maintainer runs the check
    Then it fails, naming the package and "python3"
