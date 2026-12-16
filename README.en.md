# local-ai

[中文](README.md)

**local-ai is an AI work assistant for local clusters, helping users perform system administration, software development and everyday file tasks through natural language.**

It connects a locally hosted model with tools in the terminal. Users describe a task; the assistant examines project files and actual command results, then uses tools within the scope of the user’s authorization. The project uses vLLM for inference and OpenCode for interaction and tool execution, bringing installation, connectivity, configuration and offline delivery into a reusable workflow.

## What it helps with

- **System and cluster administration**: inspect system state, analyze logs, troubleshoot services and access remote hosts through SSH as needed.
- **Scripts and software**: read projects, write and modify scripts or code, run validation and work with Git.
- **Files and documents**: organize files, process data, and read and analyze PDFs, images, Word, Excel and PowerPoint content. Document conversion requires the relevant client dependencies.
- **Compute workloads**: prepare, submit and track jobs in existing Slurm or Kubernetes environments as requested.

These are typical uses. Available actions depend on user authorization, account permissions, installed tools and model capabilities.

## How it works

| Component | Responsibility |
|---|---|
| Model server | Runs a model through vLLM on a GPU server and exposes an HTTP API; the current default is DeepSeek-V4.1-Flash |
| Work client | Runs OpenCode on the BCM head node, reads task files and executes file, shell, Git and SSH tools as the current user |
| Deployment and delivery tools | Manage hardware profiles, models and images, service instances, client configuration, and offline media preparation, export and import |

Inference and task execution run separately. The client needs no GPU, and client and server CPU architectures can differ. An online preparation host can prepare server images and models for other target platforms. Profiles referencing the same model and revision can reuse the model files; see [offline deployment](docs/en/offline.md).

The managed server currently uses the NVIDIA toolchain. See the profile table below and [validation](docs/en/validation.md) for hardware acceptance scope. The client connects through a compatible model API; other backends still require model and tool-calling compatibility checks. The project currently provides no multi-tenant gateway or user quotas and is intended to operate within existing account permissions and network management.

## Versions and defaults

The current version is v3.0.0. Examples download complete source from this tag; ./local-ai --version should report 3.0.0. See the [release notes](docs/en/release-3.0.0.md) and [validation record](docs/en/validation.md) for changes and acceptance coverage.

| Item | Current behavior |
|---|---|
| OpenCode | Fresh online installs default to **1.19.6**; existing installs reuse their version; automatic updates are disabled |
| Default model | **DeepSeek-V4.1-Flash**, with a fixed recipe revision and image digest |
| Flash 1214 | Explicitly select a profile such as `b300-tp4-1214` and use its served model name `DeepSeek-V4.1-Flash-1214` on the client |

Defaults remain pinned rather than following upstream automatically. Updating local-ai, upgrading an existing OpenCode installation and switching models are separate operations; see [updates](#update-an-existing-installation). Flash 1214 has four-B300 workflow acceptance; see [release notes](docs/en/release-3.0.0.md) and [validation](docs/en/validation.md) for each profile's scope.

## Installation conventions

| Object | Meaning |
|---|---|
| GPU001 | Eight-card B300 server; main workflow uses GPUs 0–3 |
| bcm-headnode / alice | BCM host and client user |
| /raid/local-ai | Each host's installation root: the extracted directory |
| /home/alice/project | BCM task directory |
| a / 18000 | Main instance and API port |
| http://GPU001:18000/v1 | Model address; substitute a reachable hostname/IP |

Use appropriate sudo/Docker permissions; root may omit sudo. Data defaults follow the launcher directory. These examples set neither LOCAL_AI_DATA_DIR nor --data-dir.

## Prerequisites

See [server software prerequisites](docs/en/prerequisites.md) for Docker CE, containerd, driver and CDI requirements and checks.

GPU001: Linux, Python 3.10+, Bash, curl, tar, compatible NVIDIA driver, CDI-capable Docker API 1.49+, and NVIDIA Container Toolkit. Obtain GPU allocation and sufficient resources.

BCM: Linux AMD64/ARM64, Python 3.10+, Bash, curl, tar, Git, rg, util-linux script and access to GPU001:18000. No GPU, CUDA, Docker, Node.js or npm is needed. SSH tool tasks require OpenSSH.

| Profile | Server CPU / image | Local GPUs | Engram | Validation |
|---|---|---|---|---|
| b300-tp4 | AMD64 / linux/amd64 | 4 B300 | GPU | Hardware validated |
| b300-tp4-dspark | AMD64 / linux/amd64 | 4 B300 | GPU | Optional single-user recipe; see validation |
| b200-tp4-cpu | AMD64 / linux/amd64 | 4 B200 | CPU | Hardware validated; see validation |
| b200-tp4 | AMD64 / linux/amd64 | 4 B200 | GPU | Hardware validated; see validation |
| rtx6000d-tp8 | AMD64 / linux/amd64 | 8 RTX 6000D | CPU | Experimental: eight-GPU API smoke and native-client tool round trip passed |
| gb300-tp4 | ARM64 / linux/arm64 | 4 GB300/B300 | GPU | Hardware validated, user confirmed |
| gb200-tp4 | ARM64 / linux/arm64 | 4 GB200/B200 | GPU | Experimental candidate, no hardware validation |
| rubin-tp2-framework | ARM64 / linux/arm64 | 2 Rubin/VR200 (planned) | CPU (planned) | Planning-only framework, deployment blocked |
| gb300-tp2 | ARM64 / linux/arm64 | 2 GB300/B300 | CPU | Upstream recipe, unvalidated |

See [B200 deployment](docs/en/deployment.md#b200-four-gpu-hardware-validated) for CPU/GPU Engram comparison. Both are hardware validated with separately recorded coverage and do not inherit B300 performance results. Confirm both B200 recipes with ./local-ai profiles.

The independent `rtx6000d-tp8` profile requires at least 85000 MiB per GPU and 256 GiB available host RAM. It uses a separately pinned SM120 image, 32K context, one sequence and text input, without DSpark or CUDA graphs. See [RTX 6000D deployment](docs/en/rtx6000d.md) for installation, eight-GPU startup and BCM commands. Explicitly select served model `DeepSeek-V4.1-Flash-SM120` on the client. Full 32K boundaries, concurrency and sustained stability remain unvalidated. The main workflow below continues to use four B300 GPUs; follow the dedicated guide for RTX 6000D.

The catalog also includes a GB200 TP4 candidate and a Rubin TP2 framework. See [GB200 and Rubin](docs/en/gb200-rubin.md)
for synthetic plans, Rubin blockers and future acceptance. Rubin's 288GB per GPU motivates
two-GPU capacity evaluation with planned CPU Engram offload, not a claim of model readiness.

BCM architecture is independent. Profiles use GPUs visible to one OS. GB300 TP2 checks at least 256 GiB MemAvailable; B300 acceptance does not cover GB300.

Validated baseline: Ubuntu 24.04, driver 580.126.20, Docker 29.2.1, Toolkit 1.19.1. DeepSeek-V4.1-Flash weights occupy about 510 GB; allow additional images, caches and a complete dist/ copy. Model/revision configuration is covered in [development](docs/en/development.md#model-and-client-compatibility).

## 1. Install and start on GPU001

Download into an empty directory and check Docker, GPUs and CDI:

```bash
sudo install -d -o "$(id -u)" -g "$(id -g)" /raid/local-ai
curl -fL --retry 3 https://github.com/junli-nv/local-ai/archive/refs/tags/v3.0.0.tar.gz -o /tmp/local-ai-source.tar.gz
tar -xzf /tmp/local-ai-source.tar.gz --strip-components=1 -C /raid/local-ai
cd /raid/local-ai
./local-ai --version
./local-ai profiles
docker version
docker info --format 'Server={{.ServerVersion}} Driver={{.Driver}} Root={{.DockerRootDir}}'
nvidia-smi
systemctl status nvidia-cdi-refresh.service nvidia-cdi-refresh.path --no-pager
nvidia-ctk cdi list
```

The Docker client must connect to the local daemon. Complete CDI setup below before installing model assets or starting the service.

### Configure GPU CDI definitions before first deployment

On GPU001, compare `nvidia-ctk cdi list` with `nvidia-smi --query-gpu=index,uuid --format=csv,noheader`. Each selected GPU 0–3 must have a `nvidia.com/gpu=GPU-...` UUID alias, without duplicate or conflicting definitions.

The one-shot `nvidia-cdi-refresh.service` may be inactive (dead) after success; verify its last execution reports `status=0/SUCCESS`, rather than relying on systemctl's exit code. For missing aliases, failed refreshes or absent units, complete [CDI setup](docs/en/deployment.md#cdi-setup) before continuing.

Initial inspect No such image is expected. A pull error involving metadata.db requires [storage recovery](docs/en/deployment.md#docker-storage-failures). Docker active does not prove storage health. --data-dir does not move Docker/containerd databases; never share active databases across nodes.

### Install resources and start the instance

After Docker and CDI preflight succeeds:

```bash
./local-ai install --role server --profile b300-tp4
./local-ai server plan --host 0.0.0.0 --gpus 0,1,2,3 --name a --port 18000
./local-ai server start --host 0.0.0.0 --gpus 0,1,2,3 --name a --port 18000
./local-ai server status --name a
```

This server install command saves the inference profile, not the BCM endpoint; configure the client address in step 2. install reuses complete assets without starting GPUs. plan produces a plan; start checks live occupancy without terminating other tasks.

start waits up to 600 seconds, showing NOT READY/log paths during loading and compilation. A running container and /health HTTP 200 produce READY in terminal/runtime logs. status checks current readiness: exit 0 when ready, exit 1 with a reason otherwise.

| Evidence | GPU001 location / command |
|---|---|
| Installation/download/export/management | /raid/local-ai/install.log |
| Weights/compilation/warmup/READY | /raid/local-ai/instances/a/server.log |
| Live progress | tail -f /raid/local-ai/instances/a/server.log |
| Current status | ./local-ai server status --name a |

Add --wait-timeout 1200 for longer startup. Timeout exits 1; Ctrl+C returns 130; both retain the container. Check logs/status first. A historical READY, running container or listening port alone is insufficient.

--host 0.0.0.0 listens on all IPv4 interfaces; default is 127.0.0.1. BCM uses the host address, never 0.0.0.0. API keys/HTTPS are not configured; restrict network access. Address changes require [instance replacement](docs/en/deployment.md#replace-an-instance).

For single-user generation, optional b300-tp4-dspark and explicit --warmup are described in [deployment](docs/en/deployment.md#single-user-dspark-and-explicit-warmup). READY confirms API health; WARMUP COMPLETE confirms the bounded inference suite. Existing instances require explicit replacement to change recipes.

Benchmarks generate actual GPU requests. Once resource use is authorized, follow the [local performance benchmark](docs/en/commands.md#local-performance-benchmark); only its mock-API logic is currently validated.

## 2. Install and use on BCM

Log in as alice on bcm-headnode and use BCM's own empty directory:

```bash
sudo install -d -o "$(id -u)" -g "$(id -g)" /raid/local-ai
curl -fL --retry 3 https://github.com/junli-nv/local-ai/archive/refs/tags/v3.0.0.tar.gz -o /tmp/local-ai-source.tar.gz
tar -xzf /tmp/local-ai-source.tar.gz --strip-components=1 -C /raid/local-ai
cd /raid/local-ai
```

**Install the client, optionally saving a default address:** run this on BCM, substituting the actual server address:

```bash
./local-ai install --role client --endpoint http://GPU001:18000/v1
```

Client installation also applies Chinese general rules to the running user's ~/.config/opencode/AGENTS.md (or its XDG_CONFIG_HOME location). Existing content is retained, changes are backed up and only the managed block is updated on reinstall. Add --instructions bcm for BCM rules, --instructions-language en for English, or --instructions none for asset-only preparation or self-managed rules. Install as the actual chat user; sudo/root configures only that user. Exit and resume existing chats afterward. See [personal rule setup](templates/opencode/en/agent-instructions.md).

This optional initial default is saved in **BCM's /raid/local-ai/installation.json** after installation succeeds. GPU server installation does not configure the BCM address. Later changes use config, as shown below.

The default address is optional. To omit it, use ./local-ai install --role client and pass --endpoint to every chat invocation. One BCM client installation can connect to many services.

For an existing client without a saved address, use config set endpoint URL or specify chat --endpoint URL. Changing connection settings does not require installation.

Create or select the actual user's project directory:

```bash
mkdir -p /home/alice/project
```

This example saved GPU001:18000, so the following chat commands may omit --endpoint. Without a saved default, add --endpoint URL to each chat command.

```bash
# API/model check without generation
./local-ai chat --check
# Interactive chat
./local-ai chat --project /home/alice/project
# One task, then exit; hostname should return the BCM hostname
./local-ai chat run --project /home/alice/project 'Use bash to run hostname and report its actual output.'
```

All three commands use GPU001:18000. chat --endpoint URL overrides one invocation without changing the saved address. Another port is introduced only for a [second instance](docs/en/deployment.md#two-instances-and-multiple-users).

### Batch tasks, managed execution and documents

`./local-ai chat run --prompt-file task.txt` reads a task file; `./collect.sh | ./local-ai chat run --prompt-file -` reads standard input. Batch mode writes assistant text to stdout and heartbeat/progress to stderr. See [batch and migration](docs/en/automation.md).

Interactive [managed execution](docs/en/execution.md) supports follow-ups, pause, resume, stop and PTY input. Managed tasks keep running after chat exits. Fully read completion results only produce a toast; unread results still trigger automatic follow-up. See the [document guide](docs/en/documents.md) for PDF, Office, web and local-video dependencies and limits.

### Enable Tab completion (optional)

To enable Tab completion in Bash on GPU001 or BCM, from the program directory, run:

```bash
eval "$(./local-ai completion bash)"
```

Complete subcommands, options, fixed choices such as recipes, and local paths without extra
dependencies. This enables the current terminal; see [command completion](docs/en/commands.md#bash-command-completion)
for examples and login persistence.

### Switch reasoning during a session

With DeepSeek-V4.1-Flash, press **Ctrl+T** at the chat prompt to cycle reasoning variants and check the displayed variant. `normal` preserves the original server behavior, `low` suits simpler tasks, and `none` disables thinking. See [dynamic reasoning variants](docs/en/commands.md#dynamic-reasoning-variants) for other levels and limits. Changes affect the next message without leaving the session or restarting the GPU service. Clients opened before upgrading must exit and resume once to load the new variants. OpenCode may remember a selection; choose `normal` explicitly to restore the original behavior.

### Configure the default connection

Run on BCM from /raid/local-ai. For example, save GPU001 as the default (substitute another URL to change it):

```bash
./local-ai config show
./local-ai config set endpoint http://GPU001:18000/v1
```

config only updates settings: it does not install, download or connect. config show reports the settings file and configured endpoint/model. You may directly edit endpoint/model in the existing /raid/local-ai/installation.json; preserve other fields and valid JSON. Changes apply to the next chat invocation. Null in show means no explicit default. The file belongs to this installation and is shared by users of that directory; edit permission is required.

Use config set model ID for a persistent model default. config unset endpoint requires explicit --endpoint on subsequent chat commands; config unset model restores the catalog fallback. These do not remove resources or histories. chat --endpoint/--model remain invocation-only overrides.

### Connect to multiple services from one BCM

One client installation can connect to many nodes. GPU002 below is another deployed model server, also on port 18000. Both nodes advertise the same model ID in this example:

```bash
# Check GPU002 for this invocation
./local-ai chat --endpoint http://GPU002:18000/v1 --check
# GPU002 runs inference; tools still execute on BCM
./local-ai chat --endpoint http://GPU002:18000/v1 --project /home/alice/project
# Without an override, return to the saved GPU001 default
./local-ai chat --project /home/alice/project
```

chat --endpoint neither rewrites installation.json nor requires reinstallation. --check reports the actual endpoint and model.

For a different model on GPU002, also pass --model with its advertised ID. If that ID is other-model:

```bash
./local-ai chat --endpoint http://GPU002:18000/v1 --model other-model --check
```

--model is also invocation-only and otherwise uses the installed default, with advertised IDs reported on mismatch. User-local history is independent of endpoint and installation paths; ad-hoc --endpoint shares the selected history. --session ID/--continue use that history while retaining project directories. [Associate missing legacy records once](docs/en/commands.md#replace-a-server-and-retain-sessions); ordinary server switching requires no history update.

After exiting interactive chat, copy the displayed local-ai chat --session command to restore the session and project. Use chat --continue to resume the latest session. Mouse capture/clipboard bindings are disabled by default; use terminal copying/pasting and keyboard navigation. See [session resume and terminal copying](docs/en/commands.md#resume-and-terminal-clipboard).

Tasks include hardware troubleshooting, scripts, services and Slurm/Kubernetes jobs. SSH queries use current-user permissions, independently of inference profiles. Rules are in [AGENTS.md](AGENTS.md); the no-probing constraint applies only to pure server plan --inventory.

## Update an existing installation

Update the local-ai program directory on GPU001 and BCM separately using the [update guide](docs/en/update.md). The updater preserves resources, connection settings and running instances, and supports activity checks, program backups and rollback. Program backups exclude private chat history.

**To upgrade existing OpenCode to 1.19.6:** exit chat on BCM, [back up private history](docs/en/automation.md), then run from the actual installation directory:

```bash
cd /raid/local-ai
./local-ai install --role client --client-version 1.19.6
./local-ai chat --check
```

Retain the installation's instruction options such as `--instructions bcm`. For custom client directories and offline upgrades, see [client upgrades](docs/en/update.md#upgrade-opencode). New or resumed chats use the new client without restarting GPU inference. `chat --check` only checks the connection/model, not native-client or history-migration compatibility.

Switching to Flash 1214 separately requires preparing its model, explicitly replacing the GPU instance and setting BCM's model name; follow [model selection](docs/en/deployment.md#select-a-model-and-profile). Program updates alone do not upgrade installed OpenCode or replace running models.

## Export and offline installation

Online preparation can use any CPU architecture: prepare --profile selects target images and pinned models without executing the target image. See the [mixed-architecture procedure](docs/en/offline.md#scenario-2-download-on-an-online-preparation-host). This functionality is included in the current release.

This is a separate migration scenario. Export server images/models on the **source GPU host**, then verify/extract and run install --offline on the **new GPU host**. A BCM export normally carries client assets and cannot replace the GPU server bundle.

For air-gapped chat, use `npm_config_offline=true ./local-ai chat` to avoid waiting on the external npm registry during OpenCode initialization. Alternatively, follow [persistent setup](docs/en/offline.md#persistent-npm-offline-mode) using `/etc/profile.d/local-ai.sh` on a dedicated air-gapped node (or a personal `~/.profile`). The npm offline setting is for offline/air-gapped use only; PATH and Bash completion work online too. `install --offline` does not persist this environment variable.

Complete commands are maintained only in the [offline guide](docs/en/offline.md). Choose a route:

- [Export an existing installation and import it elsewhere](docs/en/offline.md#scenario-1-export-an-installed-environment).
- [Prepare both roles online, then install offline](docs/en/offline.md#scenario-2-download-on-an-online-preparation-host).

Both routes specify execution hosts, files to transfer, checksums, offline import and acceptance, including BCM client deployment. Drivers/Docker remain target prerequisites; host-local instances and private histories are not carried. Development checks are in the [development guide](docs/en/development.md).

## Documentation

| Document | Purpose |
|---|---|
| This page | First online installation, startup, chat, configuration and migration links |
| [Deployment](docs/en/deployment.md) | CDI, storage recovery, instance replacement, DSpark/warmup and multiple instances |
| [Command manual](docs/en/commands.md) | Options, defaults, exit codes, session resume and client versions |
| [Persistent instructions](templates/opencode/en/agent-instructions.md) | Automatic general/BCM templates, personal-rule backups, managed blocks, loading checks and prompt references |
| [Offline deployment](docs/en/offline.md) | Existing-installation migration or online preparation |
| [Updates](docs/en/update.md) | Program updates, OpenCode 1.19.6 upgrades, backups and rollback |
| [Batch and migration](docs/en/automation.md) | One-shot tasks, files/pipes and private history backup/restore |
| [Document guide](docs/en/documents.md) | PDF, Office, web, local video and optional dependencies |
| [Validation](docs/en/validation.md), [performance](docs/en/performance.md) | Recorded evidence, historical comparisons and unvalidated scope |
| [Architecture](docs/en/architecture.md), [development](docs/en/development.md) | Design, extension and contributor handoff |
| [Messages during execution](docs/en/client-steering.md), [managed tasks](docs/en/execution.md) | Synchronous baseline and v2 managed tasks, follow-ups and pause/stop |

Versioned release notes and dated validation records remain available for traceability; use this page and its linked guides for current installation steps.

## License

Project code is licensed under the [Apache License 2.0](LICENSE). See [LICENSES.md](LICENSES.md) for historical licensing and [AUTHORS.md](AUTHORS.md) for maintainer information. Third-party components retain their respective licenses.
