# TEMPLATE: copy to features/<capability>/<ID>.feature and replace every
# placeholder. Tag the feature with the requirement ID and each scenario with
# a scenario ID listed in the requirement record.
@CAP-001
Feature: TEMPLATE capability behavior
  As a <persona from product/personas.md>
  I want <capability>
  So that <outcome from the requirement's intent>

  # One scenario per distinct observable outcome. Cover the main success path
  # and every rejection or error case the requirement's rules imply.

  @CAP-001-S01
  Scenario: TEMPLATE observable outcome
    Given <state of the world before the action>
    When <the one action the actor takes>
    Then <what the actor or another system can observe>
