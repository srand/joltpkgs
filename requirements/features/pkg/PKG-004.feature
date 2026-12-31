@PKG-004
Feature: Using a package
  As a package consumer
  I want a package to work once I require it
  So that I don't have to know how the library is built or installed

  @PKG-004-S01
  Scenario: A program with two libraries
    Given a C++ program that includes fmt/core.h and zlib.h
    And its task requires "fmt" and "virtual.zlib" and sets nothing else but its sources
    When the consumer builds the task
    Then the build succeeds
    And the program prints the version of zlib that its recipe names

  @PKG-004-S02
  Scenario: Libraries that need a link order
    Given a C++ program that calls absl::StrCat
    And its task requires "abseil" and sets nothing else but its sources
    When the consumer builds the task
    Then the build succeeds

  @PKG-004-S03
  Scenario: A CMake project finds a package
    Given a CMake project that calls find_package(ZLIB REQUIRED)
    And its task requires "virtual.zlib"
    When the consumer builds the task
    Then the project is configured with the zlib of joltpkgs

  @PKG-004-S04
  Scenario: A header-only package
    Given a C++ program that includes nlohmann/json.hpp
    And its task requires "nlohmann.json"
    When the consumer builds the task
    Then the build succeeds

  @PKG-004-S05
  Scenario: A package's program is a tool
    Given a rule that runs a tool
    And the tool is "task lz4"
    When the consumer builds a task that uses the rule
    Then the job runs the lz4 program of joltpkgs

  @PKG-004-S06
  Scenario: The shared form links too
    Given a C++ program that calls absl::StrCat
    And its task requires "abseil { shared = true }" and sets nothing else but its sources
    When the consumer builds the task
    Then the build succeeds

  @PKG-004-S07
  Scenario: A tool that needs another program
    Given a rule that runs a tool and uses no host program
    And the tool is "task bison"
    When the consumer builds a task that generates a parser with the rule
    Then the job writes the parser

  @PKG-004-S08
  Scenario Outline: A project finds a package that is built with autotools
    Given a <build system> project that looks for the pkg-config module "libffi"
    And its task requires "libffi"
    When the consumer builds the task
    Then the project is configured with the libffi of joltpkgs

    Examples:
      | build system |
      | CMake        |
      | Meson        |

  @PKG-004-S09
  Scenario: A C program with a library that needs the maths library
    Given a C program that calls sqlite3_open
    And its task requires "sqlite" and sets nothing else but its sources
    When the consumer builds the task
    Then the build succeeds
