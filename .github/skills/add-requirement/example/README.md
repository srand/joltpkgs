# Example: AUTH-001

A complete, approved requirement showing the expected level of detail. It is
an example only. Do not copy it into a project as a real requirement.

What to notice:

- Every rule is specific and testable on its own (numbers, time windows,
  exact errors).
- There is one scenario per observable outcome, including the failure and
  security cases, not just the success path.
- Scenario IDs in `AUTH-001.json` match the tags in `AUTH-001.feature`
  one-to-one.
- `Then` steps describe what a caller can observe, never internal state.
- `verification.required` includes `security` and `contract` because the
  requirement touches authentication and an API.

The traceability entry, added once implementation starts, would be:

```yaml
- id: AUTH-001
  implementation:
    - internal/auth/signin.go
  evidence:
    - kind: acceptance
      ref: tests/acceptance/auth_test.go#TestAUTH001
    - kind: unit
      ref: internal/auth/signin_test.go#TestLockout
    - kind: contract
      ref: tests/contract/openapi_test.go#TestCreateSession
    - kind: security
      ref: internal/auth/signin_test.go#TestErrorsDoNotRevealRegisteredEmails
```
