# Capabilities

One directory per capability, named with the lower-case capability slug
(`auth/`, `billing/`). Each requirement is a pair of files named by its ID:

```
features/auth/
  AUTH-001.json
  AUTH-001.feature
```

Start from `../templates/requirement.json` and `../templates/scenario.feature`.
Replace every placeholder. Never leave a copied template here unedited: an
agent may read it as a real requirement.

## Capabilities

| Code | Directory | Covers |
| --- | --- | --- |
| `PKG` | `pkg/` | What every package does: its name, pinned source, the `shared` and `pic` parameters, what it exports to consumers, how its source is patched, and stating its license |
| `CATALOG` | `catalog/` | Which packages exist and what makes one available; requirements of a single package that differs in a way consumers notice |
| `USE` | `use/` | Including joltpkgs in a workspace, and what the consumer's machine provides |
| `TEST` | `test/` | The test program of each package, and the command that tests a package and everything that depends on it |

See `../README.md` for ID rules, the status lifecycle, and verification kinds.
