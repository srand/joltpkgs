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
    Given a task that builds a shared library
    And it requires "zlib { pic = true }"
    When the consumer builds the task
    Then the shared library links
