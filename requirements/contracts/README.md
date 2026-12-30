# Technical contracts

Machine-readable definitions of every interface other systems or clients rely
on:

- HTTP APIs: OpenAPI 3.1 (`openapi.yaml`)
- Events and messages: AsyncAPI
- Shared data shapes and files: JSON Schema

Reference the requirement that motivates each operation or schema, using the
`x-requirements` extension in OpenAPI and AsyncAPI, or `$comment` in JSON
Schema:

```yaml
paths:
  /sessions:
    post:
      operationId: createSession
      x-requirements: [AUTH-001]
```

Requirements refer to a contract by file and operation or schema name, for
example `contracts/openapi.yaml#createSession`.

Change a contract only for an approved requirement or an accepted ADR. Do not
add endpoints or fields speculatively.

Delete `openapi.yaml` if the project has no HTTP API.
