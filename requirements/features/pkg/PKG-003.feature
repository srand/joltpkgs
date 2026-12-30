@PKG-003
Feature: Static and shared libraries
  As a package consumer
  I want to choose the form of a library in one way for all packages
  So that it fits the program I build

  @PKG-003-S01
  Scenario: A static library by default
    When the consumer builds "zlib"
    Then its artifact holds libz.a
    And no libz.so

  @PKG-003-S02
  Scenario: A shared library on request
    When the consumer builds "zlib:shared=true"
    Then its artifact holds libz.so
    And no libz.a

  @PKG-003-S03
  Scenario: The choice reaches the packages it requires
    When the consumer builds "libpng:shared=true"
    Then the zlib that libpng is built with is "zlib:shared=true"

  @PKG-003-S04
  Scenario: A static package linked into a shared library
    Given a compiler that doesn't make position independent code by default
    And a task that builds a shared library
    And it requires "zlib" and "fmt" and sets nothing else but its sources
    When the consumer builds the task
    Then the shared library links

  @PKG-003-S05
  Scenario: The library that upstream wants shared
    When the consumer builds "onetbb"
    Then its artifact holds libtbb.so
    And no libtbb.a

  @PKG-003-S06
  Scenario: A program with a shared library that needs another
    Given a C program that calls png_create_read_struct
    And its task requires "libpng { shared = true }" and sets nothing else but its sources
    When the consumer builds the task
    Then the program runs with the shared libpng and the shared zlib beside it

  @PKG-003-S07
  Scenario: Both forms in one program are documented as unsupported
    When the consumer reads how to use the packages in README.md
    Then it says to use one form of a package, static or shared, in a program
    And it says why

  @PKG-003-S08
  Scenario: A package that comes in one form
    Given the package "dbus" has no parameter "shared"
    When the consumer reads the comment above the task "dbus"
    Then it says that libdbus is always shared, and why
