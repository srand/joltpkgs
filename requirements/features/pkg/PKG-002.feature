@PKG-002
Feature: Pinned source
  As a package consumer
  I want every package built from a pinned source
  So that I link the same code as everyone else who uses the revision

  @PKG-002-S01
  Scenario: A build of a package uses the pinned source
    Given an empty cache
    When the consumer builds "zlib"
    Then jolt downloads the archive that the recipe names
    And the build succeeds

  @PKG-002-S02
  Scenario: A source that changed upstream is refused
    Given the server returns other bytes for the source of "zlib" than the recipe's SHA-256 is of
    And an empty cache
    When the consumer builds "zlib"
    Then the build fails with an error that names the expected and the actual hash
    And nothing of "zlib" is built

  @PKG-002-S03
  Scenario: There is no version parameter
    When the consumer builds "zlib:version=1.2.13"
    Then the build fails with an error saying that zlib has no parameter "version"

  @PKG-002-S04
  Scenario: An uploaded file has its reason in the recipe
    Given the source of "gmp" is a release file that the project uploaded
    When the consumer reads the recipe of "gmp"
    Then a comment says why the file is used rather than the archive of a tag
