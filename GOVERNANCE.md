# Governance

Open Billie follows the shared goat governance model. This document describes how it applies to this repository. [Goatcore governance](https://github.com/USAREUR-AF/goatcore/blob/main/GOVERNANCE.md)

## Roles

| Role | Who | What they can do |
|---|---|---|
| **Maintainers** | members of the GitHub team `@USAREUR-AF/goat-owners` | administer this repository, approve and merge pull requests, cut releases, and decide project-level questions, subject to their GitHub permissions |
| **Code owners** | listed in [CODEOWNERS](.github/CODEOWNERS) | review pull requests touching their paths. GitHub repository rules determine which reviews are required |
| **Contributors** | anyone | open issues and pull requests under [CONTRIBUTING.md](CONTRIBUTING.md) |

## Decisions

- **Day-to-day technical decisions** are made by the contributor doing the work, subject to pull-request review.
- **Architectural decisions** include a plain-language rationale and record any decision they supersede. Record Open Billie decisions in this repository and link the relevant goatcore decision when the change depends on an architecture shared across projects. [Open Billie architecture](docs/architecture) · [Goatcore decision records](https://github.com/USAREUR-AF/goatcore/tree/main/docs/adr)
- **Project-level decisions** (licence, scope, governance, releases, new repositories) are made by consensus of the maintainers. Where consensus is not reached after discussion, the maintainers decide by simple majority.

## Becoming a maintainer

Sustained, high-quality contribution over several pull requests; demonstrated judgment in review and design discussion; nomination by a maintainer and no objection from another maintainer within seven days. Maintainers who are inactive for six months are asked whether they wish to remain; those who step down are thanked in the release notes.

## Releases

A maintainer tags an eligible commit on `main` with `v<version>`, matching `deploy/VERSION`. The release workflow builds, signs, verifies, and publishes the artifacts. Version numbers follow semantic versioning for the released component. Before 1.0, minor releases may change interfaces. See the [release procedure](RELEASING.md) and [changelog](CHANGELOG.md).

## Code of conduct

The [Code of Conduct](CODE_OF_CONDUCT.md) describes how to report conduct concerns privately. Follow the [security policy](SECURITY.md) for vulnerability reports.
