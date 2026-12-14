# Release review: 0.3.0

The review the [release checklist](../OPEN_SOURCE_RELEASE_CHECKLIST.md) asks for before a platform or kid artifact is distributed: what the release ships, file by file, and its SBOMs and licence notices for each image digest and architecture.

State: **reviewed for amd64 and arm64**, on the files of the release workflow's dry run 46159431156 on `main` at 7b7fcc9. The checklist boxes for the contents and the SBOMs are ticked.

## What was reviewed

The `signed` artifact of the dry run of `release.yml` (run 46159431156, *Signed platform release*, by hand on `main` at 7b7fcc9). Its 14 files are the 14 `SHA256SUMS` lists, and every one matches. `SHA256SUMS`, both `.deb`s, both platform tarballs and both `SHA256SUMS-<arch>` verify with `cosign verify-blob` against `release.yml` on `main` and the GitHub Actions issuer. The tagged build makes the same files from the same commit. An earlier local amd64 build, made with the build job's steps, was reviewed the same way and agreed.

| File | amd64 | arm64 |
|---|---:|---:|
| `billie-platform_0.3.0-<rev>_<arch>.deb` | 1.0 MB | 0.98 MB |
| `billie-platform-0.3.0-<rev>_<arch>.tar.gz` | 1.3 MB | 1.2 MB |
| `SHA256SUMS-<arch>` | 215 B | 215 B |
| `billie-kid-weather-station-bite_0.1.0_<arch>.tar.gz` and `.sha256` | 30 MB | 30 MB |
| `billie-kid-weather-station-bite_0.1.0_<arch>.spdx.json` | 2.5 MB | 2.5 MB |
| `billie-platform_0.3.0-<rev>_<arch>.crates.spdx.json` | 62 KB | 62 KB |

## Contents, file by file

**Platform package.** For each architecture it holds 35 files under `/opt/billie/platform/releases/<version>/`, plus `DEBIAN/control` and `DEBIAN/postinst`:
- the CLI and its 10 helper scripts (`bin/`), and the translator binary;
- `VERSION`, `LICENSE`, `NOTICE`, `THIRD_PARTY_NOTICES.md` and `THIRD_PARTY_CRATES.txt`;
- `schemas/kid-manifest.schema.json`;
- the local Ansible plays, inventory and `ansible.cfg` (`platform/`), and 11 templates.

The package's control file names the version `0.3.0+7b7fcc9`, its architecture, and the dependencies bash, ansible-core, podman, systemd, python3, python3-yaml, python3-jsonschema, openssl and curl. The two architectures' trees are the same file for file, except the translator binary, which is an x86-64 or an AArch64 ELF. `platform/bootstrap.yml` pins NetBird's signing key by fingerprint. `THIRD_PARTY_CRATES.txt` is the file in the source tree. The tarball holds the same tree. `tools/check_release_artifact.py` passes for both architectures: it checks that the two match and that the tree holds no key, `.env`, inventory or host variables. Each file was read in the earlier local build. The dry run's tree differs from it only in four places, and each was read again: the translator binary; `platform/bootstrap.yml`, with the NetBird key pin (#52), now the file in the source tree; `THIRD_PARTY_NOTICES.md`, with its section on crate notices; and the added `THIRD_PARTY_CRATES.txt`. They hold no credentials, real sensor data, deployment addresses or site names. The one address is the Zenoh image the platform runs, pinned by digest.

**Kid bundle.** It holds `billie-kid.yaml`, `bundle.json`, `SHA256SUMS` and `image.oci.tar`:
- **Image:** linux/amd64 (OCI manifest `sha256:a82d42da…`) and linux/arm64 (`sha256:f5976807…`), each with 6 layers, on Debian 12.12-slim. The kid binary is an x86-64 or an AArch64 ELF. `bundle.json` names the platform.
- **Kid files:** `/usr/local/bin/billie-bite-kid`, the synthetic weather-station dictionary and its vectors (`/app/schemas/weather-station/`), the map to Canonical Track v2, one lookup table, and `/licenses/`: the Open Billie and first-bite licences and notices, and `THIRD_PARTY_CRATES.txt`, which is the file in the source tree.
- **Environment:** bind, port, transport, translator socket, the dictionary paths and the outputs. No secrets.
- **Not pinned:** the base images are named by tag in the Containerfile, so the bundle records the resolved digest but a rebuild may resolve another.

**Needle scan.** goatprivate's leak gate (1705 needles) ran over, for both architectures:
- the unpacked packages and tarballs;
- the bundles' files and the images' `/app` and `/licenses`;
- all four SBOMs, and the checksum files;
- the printable strings of both binaries.

It found 216 hits. Every one is upstream text, and none is ours:
- the Debian packages' maintainers in the kid SBOMs' `supplier` and `originator` fields;
- tz database file names in the kid SBOMs;
- SAPIENT specification section numbers in the translator, read as addresses.

**Licence texts.** Kept as their licences require: the Node.js licence under the OETF example (not in this release) and the files copied unchanged from goat-transformers.

## SBOMs and licence notices

| Image or binary | Architecture | Digest | SBOM | Finding |
|---|---|---|---|---|
| weather-station-bite kid image | amd64 | `sha256:a82d42da…` (OCI manifest) | `…_amd64.spdx.json`, Syft 1.57.2, 89 packages | 15 Debian packages without a declared licence. 13 have their own `/usr/share/doc/<package>/copyright` in the image. `libgcc-s1` and `libstdc++6` link their doc directory to `gcc-12-base`, whose copyright file is in the image. The decoder's 15 third-party crates are in `/licenses/THIRD_PARTY_CRATES.txt`. |
| weather-station-bite kid image | arm64 | `sha256:f5976807…` (OCI manifest) | `…_arm64.spdx.json`, Syft 1.57.2, 89 packages | The same package list as amd64, with the same findings. |
| translator, in the platform package | amd64, arm64 | the packages' `SHA256SUMS-<arch>` entries | `…_<arch>.crates.spdx.json` (the lockfile's crates, 29 records each) | 12 third-party crates (MIT, MIT or Apache-2.0, Unlicense or MIT, and goat-transformers under Apache-2.0), each with its licence text in `THIRD_PARTY_CRATES.txt` in the package. |
| Zenoh image the platform runs | amd64, arm64 | `docker.io/eclipse/zenoh@sha256:157965d7…` | Syft 1.57.2, kept with this review, not published | 18 Alpine packages, each with a declared licence. `zenohd` is not seen as a package. The platform pulls the image from its registry and does not redistribute it. |

**Fixed before this release (#48).** `tools/crate_notices.py` writes, from each lockfile, every third-party crate the binary is built from: its version, licence expression and source, and the licence files it ships, verbatim. For a crate inside a git repository it takes the files at the repository's root.
- **The translator's file:** `runtime/rust/THIRD_PARTY_CRATES.txt`, installed in the platform release beside `THIRD_PARTY_NOTICES.md`.
- **The kid's file:** `kids/examples/weather-station-bite/licenses/THIRD_PARTY_CRATES.txt`, copied into the image at `/licenses/` by the Containerfile's existing `COPY licenses/`.
- **The check:** CI fails when either file is not current.

**Still open.**
- The Syft SBOMs leave `licenseConcluded` as `NOASSERTION`. This review does not rewrite them.
- The crates SBOM lists the lockfile's crates, test-only ones included. `THIRD_PARTY_CRATES.txt` lists the ones built into the binary.

## Published history

The whole published history was scanned on 27 Nov:
- a mirror of every ref GitHub serves (98 commits; there are no tags);
- every blob (639) by object id;
- every commit's author, committer and message;
- every path name.

The scan used the same leak gate. Its hits, by kind:
- **People's names and personal mailboxes in commit metadata**, on 90 of the 98 commits.
- **Two names in files**: the earlier project's sensor package and a private organisation. Both were removed from the files on `main` by the public-text change.
- **A contributor's own DCO entry** in `CONTRIBUTORS.md`.
- **Upstream text**: the Node.js licence, and SAPIENT section numbers read as addresses.
- **A real-world test position**, replaced by a synthetic one.

Decision of 28 Nov, by the maintainer: the history is left as published, with no rewrite and no purge request. The contributor's DCO entry stays. A forward-looking commit-identity check is being installed on every public repository.

## arm64

Reviewed with amd64, on the dry run's files, above.
