@AUTH-001
Feature: Sign in with email and password
  As a registered member
  I want to sign in with my email and password
  So that I can reach my account

  Background:
    Given a member account for "ada@example.com" with password "correct horse"

  @AUTH-001-S01
  Scenario: Correct credentials start a session
    When someone signs in as "ADA@example.com" with password "correct horse"
    Then the response is a session token
    And the token expires 12 hours after it was issued

  @AUTH-001-S02
  Scenario Outline: Wrong credentials are rejected without revealing which part was wrong
    When someone signs in as "<email>" with password "<password>"
    Then the response is the error "invalid_credentials"
    And no session token is returned

    Examples:
      | email               | password       |
      | ada@example.com     | wrong          |
      | nobody@example.com  | correct horse  |

  @AUTH-001-S03
  Scenario: Repeated failures lock the account
    Given 5 failed sign-in attempts for "ada@example.com" in the last 15 minutes
    When someone signs in as "ada@example.com" with password "correct horse"
    Then the response is the error "account_locked"
    And the response says when the account can be tried again

  @AUTH-001-S04
  Scenario: The lock expires after 15 minutes
    Given the account "ada@example.com" was locked 15 minutes ago
    When someone signs in as "ada@example.com" with password "correct horse"
    Then the response is a session token
