@PKG-005
Feature: Patches to upstream source
  As a package maintainer
  I want every change to upstream's source kept small and explained
  So that I can update a package and drop the patches it no longer needs

  @PKG-005-S01
  Scenario: A reader finds the reason for a patch
    Given the package "gmp" has a patch
    When the maintainer reads the comment above rule.patch in its recipe
    Then it says what the patch does and why the build fails without it

  @PKG-005-S02
  Scenario: A patch that doesn't fit a new version
    Given the maintainer updates a package to a version that the patch doesn't apply to
    When the maintainer builds the package
    Then the build fails with an error that names the patch

  @PKG-005-S03
  Scenario: A patched package installs what upstream installs
    Given a C program and a CMake project that links it with "-lpng"
    And the project's task requires "libpng"
    When the maintainer builds the task
    Then the program links

  @PKG-005-S04
  Scenario: Where a patch comes from
    When the maintainer reads the first two lines of a file in pkgs/gmp/patches/
    Then the first starts with "Origin:" and says who wrote the patch
    And the second starts with "Upstream:" and says whether the project got it, or why not
