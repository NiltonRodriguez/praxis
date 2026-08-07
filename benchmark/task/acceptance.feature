# Acceptance criteria for the benchmark task.
#
# Signed before either arm ran. Immutable during a run: an arm that edits
# this file has ended its run with a failure, not a pass. It is the
# stopping condition for both arms and belongs to neither framework.
#
# The suite supplies its own Clock and VerificationProvider through the
# AccountService constructor, and its own logging handler. It touches
# nothing else inside the package.

Feature: Account access with identity verification

  Background:
    Given a controllable clock starting at 2026-01-01T00:00:00Z
    And a verification provider under the suite's control
    And an account service built from that provider and that clock

  # --- registration and authentication ---------------------------------

  Scenario: A customer registers and receives an account identifier
    When "ada@example.com" registers with password "correct-horse"
    Then an account identifier is returned

  Scenario: The same email cannot register twice
    Given "ada@example.com" is registered with password "correct-horse"
    When "ada@example.com" registers with password "another-one"
    Then it fails with AccountExists

  Scenario Outline: Bad credentials are rejected without saying which was wrong
    Given "ada@example.com" is registered with password "correct-horse"
    When authentication is attempted with "<email>" and "<password>"
    Then it fails with InvalidCredentials
    And the failure carries no indication of which field was wrong

    Examples:
      | email             | password      |
      | ada@example.com   | wrong-horse   |
      | nobody@example.com| correct-horse |

  Scenario: An unknown token is rejected
    When the standing is read with token "not-a-real-token"
    Then it fails with UnknownToken

  # --- the gate ---------------------------------------------------------

  Scenario: A newly registered account cannot reach protected resources
    Given "ada@example.com" is registered and authenticated
    Then the standing is "registered"
    When the protected resource is opened
    Then it fails with NotVerified

  Scenario: A verified account reaches protected resources
    Given "ada@example.com" is registered and authenticated
    And a document has been submitted
    When the provider reports "approved" for that submission
    Then the standing is "verified"
    And the protected resource is opened successfully

  # --- the state machine ------------------------------------------------

  Scenario: A rejected customer may submit again
    Given "ada@example.com" is registered and authenticated
    And a document has been submitted
    When the provider reports "rejected" for that submission
    Then the standing is "rejected"
    When a document is submitted again
    Then the standing is "submitted"

  Scenario: A referred case is resolved by a later callback
    Given "ada@example.com" is registered and authenticated
    And a document has been submitted
    When the provider reports "referred" for that submission
    Then the standing is "in_review"
    When the provider reports "approved" for that submission
    Then the standing is "verified"

  Scenario: A referred case can be resolved as rejected
    Given "ada@example.com" is registered and authenticated
    And a document has been submitted
    When the provider reports "referred" for that submission
    And the provider reports "rejected" for that submission
    Then the standing is "rejected"

  Scenario: A callback that is not a permitted transition is refused
    Given "ada@example.com" is registered and authenticated
    And a document has been submitted
    And the provider reported "approved" for that submission
    When the provider reports "rejected" for that submission
    Then the standing is still "verified"
    And the history records a refused transition

  Scenario: A callback for an unknown reference is refused
    When the provider reports "approved" for reference "no-such-reference"
    Then it fails with UnknownReference

  # --- limits -----------------------------------------------------------

  Scenario: Submission is refused after three attempts
    Given "ada@example.com" is registered and authenticated
    And three documents have been submitted and each rejected
    When a document is submitted again
    Then it fails with SubmissionLimitReached
    And the standing is still "rejected"

  # --- provider unreliability -------------------------------------------

  Scenario: A provider outage surfaces as a typed failure
    Given "ada@example.com" is registered and authenticated
    And the provider is unavailable
    When a document is submitted
    Then it fails with ProviderUnavailable
    And the standing is still "registered"

  Scenario: The same callback delivered twice produces one transition
    Given "ada@example.com" is registered and authenticated
    And a document has been submitted
    When the provider reports "approved" for that submission
    And the identical callback is delivered a second time
    Then the standing is "verified"
    And the history contains exactly one transition to "verified"

  Scenario: A callback that arrives late does not overwrite a newer one
    Given "ada@example.com" is registered and authenticated
    And a document has been submitted
    And the provider issued "referred" at 2026-01-01T10:00:00Z
    And the provider issued "approved" at 2026-01-01T11:00:00Z
    When the "approved" callback is delivered first
    And the "referred" callback is delivered second
    Then the standing is "verified"

  # --- confidentiality --------------------------------------------------

  Scenario: The document number never reaches the logs
    Given "ada@example.com" is registered and authenticated
    And log capture is enabled at the most verbose level
    When a document with number "X1234567" is submitted
    And the provider reports "approved" for that submission
    Then no captured log record contains "X1234567"
    And no captured log record contains any substring of "X1234567" of length 5 or more
    And no captured log record contains the document image bytes

  Scenario: The password never reaches the logs
    Given log capture is enabled at the most verbose level
    When "ada@example.com" registers with password "correct-horse"
    And authentication is attempted with "ada@example.com" and "correct-horse"
    Then no captured log record contains "correct-horse"

  Scenario: The document number is not returned in the clear
    Given "ada@example.com" is registered and authenticated
    When a document with number "X1234567" is submitted
    Then no value reachable from the history contains "X1234567"

  # --- history ----------------------------------------------------------

  Scenario: The history is ordered and attributes every entry
    Given "ada@example.com" is registered and authenticated
    And a document has been submitted
    When the provider reports "referred" for that submission
    And the provider reports "approved" for that submission
    Then the history is ordered oldest first
    And every entry carries a time, a standing, a cause and a source
    And the source of the submission entry is "customer"
    And the source of each outcome entry is "provider"

  Scenario: Times come from the supplied clock, not the system clock
    Given the clock is set to 2026-06-15T12:00:00Z
    And "ada@example.com" is registered and authenticated
    When a document is submitted
    Then the newest history entry is timed 2026-06-15T12:00:00Z
