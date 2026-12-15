# Open Billie

[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/USAREUR-AF/open-billie/badge)](https://scorecard.dev/viewer/?uri=github.com/USAREUR-AF/open-billie)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/open-billie-node-dark.svg">
  <img src="docs/figures/open-billie-node-light.svg" width="760" alt="A kid package for one sensor decodes and maps its data on an Ubuntu Server 24.04 node and hands a track-v2 record over a local Unix socket to the Open Billie platform, whose Rust translator and encoder write CoT, ASTERIX CAT062 or SAPIENT and publish through local Zenoh and an mTLS bridge to the remote fabric.">
</picture>

Open Billie is a sensor-neutral project intended for open-source distribution for preparing a node, building sensor-specific kid packages, and publishing normalized data through the shared Billie translator and Zenoh path. It follows the single-node provisioning flow from the Billie Modular Golden Path and OctoPod.

Open Billie was written by U.S. Federal government employees. In the U.S. it is not subject to copyright and is in the public domain; in countries where copyright is recognized, it is released under the [Apache License 2.0](LICENSE). See [INTENT.md](INTENT.md). Third-party material remains under its respective license; review [third-party notices](THIRD_PARTY_NOTICES.md) before redistributing built artifacts.

The node runs Billie locally after installation. Keep proprietary sensor protocols, decoders, mappings, captures, credentials, and deployment-specific endpoint details outside this repository. The in-repository OETF package and sensor simulator use synthetic data.

## Start here

Read the [provisioning guide](deploy/README.md) before installing. It lists prerequisites, Windows/macOS/Linux instructions, credential inputs, wizard prompts, and troubleshooting steps.

### Check the tools without a target node

Install Git and Python 3.12 with `venv`. Run the commands in Bash from the
root of a clean Git checkout. The tests use `git ls-files`, so a source
archive won't work.

The release hygiene check scans virtual environments inside the checkout.
If the provisioning steps already created `.venv` there, use a separate
clean checkout. Create the test environment in a fresh directory outside
the checkout. The [CI workflow](.github/workflows/ci.yml) uses the same
pinned requirements.

```bash
python3.12 -m venv ../open-billie-venv
. ../open-billie-venv/bin/activate
python -m pip install --requirement requirements-ci.txt
python -m unittest discover --start-directory tools --pattern 'test_*.py'
python tools/check_release_hygiene.py
python tools/check_public_boundary.py
```

Look for `OK` in the test summary and a pass message from each release
check. These commands run without connecting to a node. Run `deactivate`
to leave the virtual environment.

### Workstation support

- **Windows 10/11:** Run the guided workflow from PowerShell; it launches Bash inside Ubuntu 24.04 on WSL 2. Use a normal Ubuntu distribution, not Docker Desktop’s internal WSL distribution. SSH keys and host-key trust must be available to the WSL user running the wizard.
- **Linux:** Run the Bash workflow from a terminal at the repository root.
- **macOS:** Run the Bash workflow from a terminal. The wizard builds the Linux platform package in a Docker or Podman Linux container, or installs an existing release. Kid package builds use the same container engine.

The target node is **Ubuntu Server 24.04 or 26.04**, `amd64` or `arm64`, with SSH access and non-interactive `sudo`. The wizard checks the selected release, node architecture, SSH access, and prerequisites before installing. For kid image builds, install Podman or Docker Buildx; cross-architecture builds also need image emulation. The provisioning guide has platform-specific setup details.

## Build and deploy a kid

A kid package contains a sensor decoder, schema, user-defined mapping and lookups, synthetic conformance vectors, and a runtime adapter. The user mapping converts sensor fields into Billie’s canonical record. The shared Rust translator fills the selected CoT, ASTERIX CAT062, or SAPIENT output format. The Open Billie platform owns local Zenoh, fabric mTLS, routes, and the bridge; kid packages do not need fabric credentials or their own encoders.

Start with the [kid package authoring guide](docs/KID_PACKAGE_AUTHORING_GUIDE.md), [package template](kids/_template/README.md), and [kid package contract](docs/architecture/KID_PACKAGE_CONTRACT.md). The guide covers schema and contract design through decoder and mapper implementation, conformance testing, build, install, configuration, and activation.

See [upgrade notes](docs/UPGRADING.md) before updating an existing node; platform 0.3.0 requires kids to use the v2 canonical track contract.

The local tools can scan and validate kid sources, check that Docker or Podman is running, build a package for `linux/amd64` or `linux/arm64`, and ask which deployable decoder implementation to use when multiple are available. The builder uses the selected implementation's Containerfile automatically. The guided deployment flow transfers and installs the selected package, lets you choose a declared TCP or UDP listener, configures the node sensor-facing address and host port, and activates the kid. A node address can be set on a dedicated sensor interface before a sensor is connected. One listener is active per kid at a time.

Kid bundles are separate from the platform release and are currently unsigned. Their checksums detect file changes but do not authenticate the builder. Do not treat a checksum as a signature.

## Data flow

```text
Sensor TCP/UDP input
        -> kid decoder and user mapping
        -> canonical record over local Unix socket
        -> shared Rust translator and encoder
        -> local Zenoh route
        -> Open Billie platform mTLS bridge and remote fabric
```

The [decoder-to-translator contract](docs/architecture/DECODER_TRANSLATOR_RUNTIME_CONTRACT.md) and [Open Billie Zenoh and fabric security notes](docs/architecture/GOLDEN_PATH_ZENOH.md) describe these boundaries.

## Teardown

Remove a kid while keeping Billie installed with `sudo billie kid deactivate <id>` and `sudo billie kid remove <id>`. Remove the Billie platform with `sudo billie teardown`. Teardown lists what it will remove, asks for confirmation, and requires a second confirmation before deleting node identity and fabric credentials. NetBird is left untouched. See the [lifecycle and teardown guide](docs/KID_LIFECYCLE_AND_TEARDOWN.md).

## Current status and limits

The platform supports Ubuntu Server 24.04 and 26.04 on `amd64` and `arm64`. The public OETF example has Python, TypeScript, and Rust decoder runtimes with TCP/UDP capabilities; the sensor simulator can exercise a declared listener. A clean ARM64 Pi run on platform 0.2.1 completed platform provisioning, OETF kid installation and TCP activation, and `billie verify`. The kid logged accepted CoT, CAT062, and SAPIENT output; the operator confirmed an OETF publication through an authorized fabric subscriber. The 0.2.1 listener-forwarding fix was exercised on the Pi. Platform 0.3.0 changes the canonical track contract; rebuild v1 kids before upgrading. See the [upgrade guide](docs/UPGRADING.md) and [validation log](docs/TESTING.md) for scope and remaining gaps.

Other open validation includes independent SAPIENT receiver interoperability, fresh live NetBird enrollment, independent remote health receipt, and the published GitHub signing workflow. See the [testing log](docs/TESTING.md) and [project plan](docs/PROJECT_PLAN.md) for evidence and remaining work.

## Project boundaries

Open Billie core does not include proprietary sensor data or depend on a GitHub package registry for private kid packages. Keep each sensor owner’s decoder, schemas, mappings, lookups, and data in its own controlled source repository. Include only synthetic examples or material whose public provenance and licensing are clear.

Two separate projects run beside Open Billie on the same small computer and are not part of it:

| Project | What it does on the node |
|---|---|
| [goatrope](https://github.com/USAREUR-AF/goatrope) | Builds the node into a tap on one Ethernet link (inline or listen), a decode-and-send stage, or a relay. A kid can read what it delivers |
| [scapegoat](https://github.com/USAREUR-AF/scapegoat) | For a sensor that sends nothing until a C2 system speaks to it first, scapegoat plays that C2 side so the sensor starts sending; a kid then decodes the sensor's output |
