@PKG-001
Feature: Predictable names
  As a package consumer
  I want package names I can guess
  So that I can require a package without searching the recipes

  @PKG-001-S01
  Scenario: A legacy name with a dash and a slash
    Given legacy Jolt had the package "protobuf/lib-lite"
    When the consumer runs "jolt inspect protobuf.lib_lite"
    Then jolt shows the task "protobuf.lib_lite"

  @PKG-001-S02
  Scenario: A virtual package gives the package it stands for
    Given a C++ program that includes zlib.h
    And its task requires "virtual.zlib"
    When the consumer builds the task
    Then the program links the library of the package "zlib"

  @PKG-001-S03
  Scenario: The version is in the package's description
    When the consumer reads the comment above the task "lz4" in pkgs/lz4/jolt.build
    Then it names LZ4 and the version that the task builds

  @PKG-001-S04
  Scenario: The recipe is where the task's name says
    Given the consumer requires "google.test"
    When they look for its recipe in pkgs/google_test
    Then jolt.build there defines the task "google.test"
