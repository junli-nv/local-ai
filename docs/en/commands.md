# User manual and command reference

> **v3.0.0** Original Flash remains the default. Append -1214 to any runnable profile. Rubin remains planning only. Use the exact served name from the plan with chat --model. Keep old weights and the original endpoint settings for rollback.

v1.4.2 decouples user-local history from servers and installation paths, including ad-hoc routes. history list inspects legacy records; history update-endpoint is a compatibility tool, not a routine switching step.

## Task diagnostics and workflow acceptance (v1.4.0)

Run v1.4.1 on BCM from /raid/local-ai; these features are available since v1.4.0, and earlier archives lack them.
Ordinary chat records private run.json, events.jsonl and requests.jsonl under the printed launch directory.
Old launches are not backfilled.

```bash
./local-ai client tasks --limit 20
./local-ai client report --run-dir /home/alice/.local/state/local-ai/services/SERVICE/logs/RUN
./local-ai chat --project /home/alice/project --run-timeout 300 --heartbeat 15 --run 'Run project tests and report results'
```

client tasks: --state-dir defaults to private client state; --limit defaults to 20 (1–1000).
client report: --run-dir is required and contains run.json. Both are read-only and invoke no model.
Reports include original endpoint/model, status, resume argv, tools and unresolved calls.
Verify files, jobs and external effects before resuming; calls are never automatically replayed.
Process exit does not establish completion of external jobs.

chat --run-timeout defaults to 0 (unlimited), applies to all batch entry points, in seconds.
Timeout cleans the local client process group and exits 124; Ctrl+C exits 130 and SIGTERM exits 143 after cleanup.
Neither undoes files or remote actions. --heartbeat defaults to 15 seconds; 0 disables batch stderr progress.
--direct-api bypasses the temporary API observer while retaining native event/task records.
Observation defaults on, binds only a random 127.0.0.1 port and closes at exit.
The observer address does not change connection or history identity; default and ad-hoc history rules are described below.
Native SDK dependencies and locks are reused by client identity into isolated config directories. Cold starts may initialize dependencies; later launches reuse existing materials without copying old connection configs or personal rules.

Request usage is taken from the API; absent cached_tokens is null, never inferred from global cache hits.
first_content_seconds measures the first nonempty text, reasoning or tool-call chunk, not an exact token timestamp.
API/tool times are separate sums and may overlap; adding them does not yield task wall time.
Network, queue and prefill cannot be separated here. latest_input_tokens/context_fraction require known API usage and model limits.
Native automatic compaction/pruning remains enabled. The plugin adds objective, constraints, evidence,
decisions and pending operations to summary requirements. Interactive /handoff requests a summary in native history,
without new execution. Model summaries still need verification; no unlimited-context guarantee is made.
observer_ready=false, malformed_records or incomplete streams indicate observation gaps, not zero work.
New metadata excludes prompts, answers, tool arguments and results; existing terminal.log/native history may contain task content.
Private records are not uploaded, exported or committed.

client workflow explicitly invokes the real model/tools in a new isolated --output directory:

```bash
./local-ai client workflow --endpoint http://GPU001:18000/v1 --client-dir /raid/local-ai/clients/amd64 --case edit-test --output /home/alice/workflow-edit
./local-ai client workflow --endpoint http://GPU001:18000/v1 --case diagnose --output /home/alice/workflow-diagnose
./local-ai client workflow --endpoint http://GPU001:18000/v1 --case resume --output /home/alice/workflow-resume
```

--endpoint uses saved settings if omitted; --model uses the configured/catalog default.
--client-dir defaults to this host's native assets. Required --case is edit-test, diagnose or resume.
Required --output must not exist. --timeout defaults to 90 seconds per turn, greater than zero and at most 3600;
API readiness checks are separate. Checks cover passing unchanged tests, correct diagnosis JSON,
same-session resumption with exactly one append, and observed tools.
result.json records correctness and per-turn wall time; full JSON events and stderr remain in that private output.
Exit codes: success 0, failure 1, interrupt 130. This small suite is not a complex-task quality rating or SLA.
Fix model/recipe/load and repeat in separate output directories when comparing client versions.

v1.4.0 and later load client-user personal instructions; see [persistent instruction setup](../../templates/opencode/en/agent-instructions.md) for paths, template composition and checks. Since v1.4.3, installation options apply personal templates automatically; chat startup does not modify personal files.

Global `./local-ai --version` prints the project version and exits. It differs from `client install --version`, which selects the native client release.

[中文（默认）](../commands.md)

## Getting started

Use [README](../../README.en.md) for first installation and this page for command lookup and operations. Download/unpack the complete program first; that directory is the installation. Run ./local-ai from /raid/local-ai here.

| Example | Meaning |
|---|---|
| GPU001 | GPU server running the model container |
| bcm-headnode | BCM host running OpenCode and local tools |
| alice; /home/alice/project | BCM user and an existing project directory; replace as needed |
| a; 18000 | Instance name and model API port on GPU001, instance identifier and HTTP API port |

Discover commands without starting a model:

```bash
./local-ai --help
./local-ai server --help
./local-ai server start --help
./local-ai chat --help
```

Syntax: ./local-ai GROUP COMMAND OPTIONS. install, prepare, export, profiles and chat have no child command. Every level supports --help. The global --debug option goes before the command group and prints a Python traceback on failure.

## All commands

| Command | Run on | Purpose and result |
|---|---|---|
| config show | BCM | Read saved defaults and configuration path |
| completion bash | Either host | Print Bash Tab completion setup without modifying files |
| config set | BCM | Change endpoint/model without installation |
| config unset | BCM | Clear endpoint/model defaults |
| install | Target host/preparation host | Prepare selected role and save settings in the installation root |
| prepare | Any preparation CPU | Prepare target images/models without executing target programs |
| export | Installed/preparation host | Complete portable bundle and SHA256, default dist/ |
| profiles | Either host | Profile catalog and validation status as JSON |
| server inventory | GPU001 | Local CPU architecture, GPU models, UUIDs and memory |
| server plan | GPU001 | JSON plan with selected devices, engine args and Docker command; no container creation |
| server start | GPU001 | Validate resources, start and wait for API readiness; report result and log |
| server status | GPU001 | Explicit READY/NOT READY result with reason, listener and log |
| server warmup | GPU001 | Explicit bounded inference warmup on a healthy managed instance; logs progress |
| server benchmark | GPU001 | Warm and benchmark a managed instance through its local API, saving a report |
| server stop | GPU001 | Stop the named instance; retain weights and host logs |
| image pull | Connected GPU preparation host | Pull the pinned image and record platform identity |
| image export | Docker preparation host | Image archive and companion lock file |
| image import | Offline GPU host | Verify archive and lock, then load the image |
| model download | Connected preparation host | Pinned config, tokenizer, index and all weight shards |
| client install | bcm-headnode | Install a selected native client release online or import local assets |
| client export | BCM preparation host | Client/public-cache archive without private history or credentials |
| chat | bcm-headnode | Connect to inference; execute tools locally as the current user |

server runs vLLM through Docker; the plan's command field shows the Docker arguments. chat connects to the specified API and starts native OpenCode. Tools do not execute inside the GPU container.

Engine options are not passed through arbitrarily; maintain model/vLLM presets in profiles.json/profiles.py. Each started instance records spec.json, args.json, docker-command.json and launch.log for inspection.

## Bash command completion

Available starting with v1.3.3.

Enable in a Bash terminal on GPU001 or bcm-headnode, from /raid/local-ai:

```bash
eval "$(./local-ai completion bash)"
```

Requires Bash 3.2+ with no additional dependencies; takes effect in this terminal.
Type `./local-ai ser` and press Tab to complete server; press Tab twice after
`./local-ai server ` to list subcommands. Complete options after `./local-ai server start --`,
recipes after `--profile `, and local paths (including spaces) after `--project ` or
`document read `. Equals forms such as `--role=client` are supported too.

Candidates follow the current parser and catalog, including LOCAL_AI_CATALOG, after upgrades.
Completion does not probe GPUs, call model APIs, download or create install.log. Free text such
as endpoints, GPU indices, instance names and session IDs is not guessed. Only Bash is supported;
no Zsh/Fish scripts are provided.

For login persistence, manually add this line to your ~/.profile. Interactive non-login Bash
must load it through your own startup configuration. The program does not edit startup files
or add the command to PATH:

```bash
eval "$(/raid/local-ai/local-ai completion bash)"
```

Registers local-ai, ./local-ai and the absolute launcher path at generation time; the local-ai
form requires PATH configuration. After moving the directory, update the startup path and enable
again. `completion bash` exits 0 with shell source on stdout, rather than JSON; configuration
read failures exit 1 with errors on stderr. Remove completion in the current terminal with:

```bash
complete -r local-ai ./local-ai /raid/local-ai/local-ai
```

## Cross-platform resource preparation

prepare downloads target-profile images and models on any preparation CPU architecture.
It probes no GPU, executes no target image, installs no client and leaves installation.json
unchanged. Available in v1.3.5. See the complete
[offline preparation route](offline.md#scenario-2-download-on-an-online-preparation-host).

--profile is required and repeatable; --data-dir selects the resource directory, defaulting
to the program root. --force refreshes images and pinned model metadata. Success returns
prepared=true and started=false; logs go to DATA_DIR/install.log. Public model downloads
use the host Python standard library with length/content checks, local reuse and resumable
transfers. Planning-only profiles and conflicting revisions in one model directory are
rejected before preparation.

```bash
./local-ai prepare --profile gb300-tp4
./local-ai prepare --profile b300-tp4 --profile gb300-tp4
./local-ai export --profile b300-tp4 --profile gb300-tp4
```

Select prepared profiles explicitly at export. install --role server/both still checks
the local CPU; model download retains its native-container path. Use prepare across platforms.

## Unified installation and complete export

install prepares resources in place, keeping ordinary source directories. --role selects server, client or both; first default is client, later defaults reuse installation records. --profile selects the server recipe. Installation never starts GPUs.
--offline uses local assets only and fails on missing files/checksums; --online allows downloads. bundle.json defaults to offline; ordinary source defaults to online. --client-version explicitly selects a release, otherwise reuse local assets. --endpoint saves the API address so later chat can omit it.
export packs the program, models, image archives, clients and recipes. --output defaults to dist/local-ai.tar with a .sha256. Repeat --profile for multiple recipes; installed recipes are the default. --client-dir includes legacy client assets; --data-dir includes legacy runtime data. Paths are relative to top-level local-ai/ and survive renaming.
Exclude dist/, old instances, logs, runtime caches, Git metadata, private histories and credentials. Source is src/, launcher is local-ai and manuals are docs/. Public clients default to clients/CPU; --state-dir keeps personal state private. Install/export logs are INSTALL_ROOT/install.log.

```bash
cd /raid/local-ai
./local-ai install --role server --profile b300-tp4
./local-ai export
./local-ai export --output dist/local-ai.tar.gz
```

install --model selects the client model ID; server installs use --profile's model and reject explicit conflicts. Server/model/chat defaults reuse installed profile/model settings; explicit arguments still override them.

On BCM, use install --role client --endpoint http://GPU001:18000/v1 instead of the server command. Each host keeps its own settings; --role both prepares both roles on a compatible host. client install/export are lower-level client-only operations and do not replace complete install/export.

For initial installation, install --endpoint writes the address to endpoint in INSTALL_ROOT/installation.json only after successful installation. Omitting --endpoint preserves an existing saved address; a fresh installation does not discover one automatically. Without a saved address, chat requires --endpoint. chat --endpoint overrides one invocation without saving it. GPU installation and BCM client settings are separate.

Since v1.4.3, install --role client/both and client install apply Chinese general rules to the running user's personal AGENTS.md by default; server-only installs do not. --instructions accepts general (default), bcm (general plus BCM), or none (no creation, modification or removal). --instructions-language accepts zh (default) or en and does not select the response language. sudo configures only its actual running user; choose none on asset-only preparation hosts. Existing content is retained and changes get a mode-0600 backup; reinstallation updates the local-ai managed block; v2.0.1 also migrates exact template copies, without writing unchanged content. Keep customizations outside that block; original v2.0.0 retains hand-copied templates; v2.0.1 migrates exact selected-template copies and preserves customizations. Symlinks, other-user files, damaged markers and write failures cause an error. JSON client.instructions (instructions on the lower-level command) reports path/status/template/language/backup; skipped has only status. Exit and resume OpenCode afterward. See [setup and recovery](../../templates/opencode/en/agent-instructions.md).

## Configure saved client defaults

config show displays the settings file and configured endpoint/model. config set KEY VALUE changes one default; config unset KEY removes it. KEY is endpoint or model. These commands perform no installation, download or API request and do not create install.log.

On BCM, from /raid/local-ai:

```bash
./local-ai config show
./local-ai config set endpoint http://GPU001:18000/v1
./local-ai config set model DeepSeek-V4.1-Flash
```

To change the persistent server, replace the URL in config set endpoint. To remove a default, use config unset endpoint or config unset model. Without an endpoint default, chat requires --endpoint; without a model default, it falls back to the catalog. Null in show means no explicit default.

You can also directly edit endpoint/model in the existing /raid/local-ai/installation.json. Keep other fields and valid JSON; the next invocation reads changes. config set validates the URL/model and preserves installation metadata. config show reports the absolute path; data-directory overrides do not move this configuration. Defaults are shared within this installation, subject to file permissions; personal histories remain separate.

## Local reuse and installation journal

Preparation checks local artifacts first. A matching pinned/platform image skips registry access.
A complete model configuration, tokenizer, index and all shards skip network downloads. Safetensors
length/offset validation is structural, not a complete SHA256 check; initial bundle installation verifies per-file SHA256 recorded in bundle.json.
A model.lock.json verifies repository/revision metadata. Without it, revision_verified=false is explicit;
a conflicting revision or truncated shard is rejected instead of silently reused.

image pull --force explicitly contacts the registry. model download --force forces a download from
the pinned revision and may transfer all weights again. Routine repeat execution does not need --force.

Installation/deployment commands append to one journal: INSTALL_ROOT/install.log for install/export. Low-level image/model/server commands use DATA_DIR/install.log; client install uses CLIENT_DIR/install.log. Each operation has an ID and records timestamps, host/version/options,
actual commands, live output, elapsed time, exit status and full exceptions. Long commands report
liveness/output-byte counts every 15 seconds. JSON stays on stdout; progress goes to stderr.
Read-only queries and plan do not create logs.

A missing local image is an expected lookup result and triggers a pull. Docker daemon, permission, or storage inspection errors are reported directly. Failed commands display an error summary on terminal stderr, limited to the last five lines with long lines shortened; complete output remains in the journal. Image pull exceptions also retain Docker's error text.

Put this global option before the command group to choose a fixed journal:

```bash
./local-ai --install-log /raid/local-ai/install.log image pull --profile b300-tp4
```

If both hosts can write the same shared directory, use the same --install-log path for a shared installation journal.
Ongoing model output remains in instances/NAME/server.log; chat history and session logs remain separate.

## Server parameters

v1.3.4 also includes the gb200-tp4 candidate and rubin-tp2-framework, neither
hardware-validated. `server plan`'s `deployable` indicates complete recipe inputs and command
generation, not validated hardware. A successful framework plan still exits 0 but returns
`deployable=false`, `command=null`, `spec.args=null` and unresolved `blockers`. Selecting a
framework for server/both install, start, image/model preparation or resource export exits 1
before logging/resource operations. See [GB200 and Rubin](gb200-rubin.md) for CPU examples and limits.

| Option | Commands | Meaning and default |
|---|---|---|
| --data-dir | server plan/start/status/stop/warmup/benchmark; image; model download | Data root: LOCAL_AI_DATA_DIR, otherwise the unpacked program directory. status actually looks up the instance by name. |
| --profile | plan/start; image; model download | Hardware/engine preset; required for image. plan/start/model default to the installed profile, otherwise b300-tp4 |
| --gpus | plan/start | Required comma-separated server indices or full UUIDs; count must match the profile |
| --name | plan/start/status/stop/warmup/benchmark | Default a; lowercase letter followed by lowercase letters, digits or hyphens; at most 32 characters |
| --host | plan/start | IPv4 listen address, default 127.0.0.1; 0.0.0.0 for all IPv4 interfaces or a local IP; no hostnames or IPv6 |
| --port | plan/start | Model API port, default 18000, range 1024–65535 |
| --wait-timeout | start only | Positive seconds to wait for API readiness, default 600; timeout exits 1 and retains the container |
| --warmup | start only | Opt in to real inference warmup after API readiness; disabled by default |
| --warmup-timeout | start only | Separate positive warmup deadline, default 600 seconds; used with --warmup |
| --timeout | warmup (benchmark below) | Positive total warmup deadline, default 600 seconds |
| --input-tokens | warmup (benchmark below) | Comma-separated positive exact input lengths; default 1024,8192,32768 as context permits |
| --concurrency | warmup (benchmark below) | Comma-separated positive request counts; default 1,2,4,8 capped at twice max-num-seqs |
| --output-tokens | warmup (benchmark below) | Positive generated length, default 256; input plus output must fit context |
| --repeats | warmup (benchmark below) | Positive passes per input/concurrency group, default 2 |
| --inventory | plan only | JSON hardware fixture instead of discovery; start does not accept it |
| --output | image export | Required destination archive path |
| --archive; --lock | image import | Required image archive and matching .lock.json |

Hardware-validated B200 TP4 profiles are b200-tp4-cpu (CPU Engram) and b200-tp4 (GPU Engram). See [deployment](deployment.md#b200-four-gpu-hardware-validated) for guards, coverage and usage.

RTX 6000D uses independent `rtx6000d-tp8`: eight GPUs, CPU Engram, 32K, one sequence and text only. On BCM explicitly pass `--model DeepSeek-V4.1-Flash-SM120`. See [RTX 6000D](rtx6000d.md) for guards, complete deployment commands and bounded acceptance.

TP is tensor parallelism: b300-tp4 uses four local B300 GPUs. See [deployment](deployment.md) for GB300 limitations. Program and data default to the unpacked directory (/raid/local-ai here). Options do not persist between commands; use the same data root for preparation, planning, starting and stopping.

On GPU001:

```bash
./local-ai server plan --host 0.0.0.0 --profile b300-tp4 --gpus 0,1,2,3 --name a --port 18000
./local-ai server start --host 0.0.0.0 --profile b300-tp4 --gpus 0,1,2,3 --name a --port 18000
./local-ai server status --name a
```

Plan neither reserves GPUs nor checks occupancy. Start checks resources and waits up to 600 seconds for API readiness; use --wait-timeout to adjust. Exit 0 means readiness was confirmed. Status checks immediately, exits 0 for READY or 1 for NOT READY/check failure, and writes no files.

The listen address affects engine arguments, instance identity and startup port checks.
Plan does not check local interface ownership. Default loopback instances stay compatible;
changing --host requires explicitly stopping, removing and recreating an existing container.
Wildcard listeners report a loopback health URL; specific IP listeners report that IP.
Managed instances still reserve the API port across interfaces.
Clients only connect to --endpoint. Administrators configure nginx/frp or other forwarding separately.
API keys/HTTPS are not configured; restrict network access. See [README](../../README.en.md).

Start immediately prints the runtime log, tail -f and status commands. When the API succeeds,
both terminal and instance server.log receive an explicit timestamped READY confirmation.
An open port alone is insufficient; HTTP 503 or a stopped container is NOT READY.
First compilation may take minutes. A past READY entry does not establish current health.

Timeout exits 1, records NOT READY and the cause, and retains the container. Container exit
records FAILED. Ctrl+C cancels waiting with exit 130 without stopping the container.
Use status afterward, or start with identical arguments to resume waiting and record readiness;
a matching running instance is not restarted. Status prints a human-readable result to stderr
and JSON ready/listening/health/log fields to stdout. It probes the container and API, not old logs.

Explicit server warmup --name a works only on a running, healthy instance owned by the selected data root, using its saved spec.json/args.json. It does not change the profile. start --warmup performs the same step after API readiness. A failure/timeout exits 1; interruption exits 130 and retains the container. Status reports warmup separately from API readiness; it never generates requests. Logs and bounded-coverage examples are in [DSpark and warmup](deployment.md#single-user-dspark-and-explicit-warmup).

## Local performance benchmark

`server benchmark` is available since v1.4.0.
Run on GPU001, the model host, from /raid/local-ai with Docker access and instance-directory read/write permissions.
Instance a must already be running with a healthy API. No BCM client or additional Python packages are required:

```bash
./local-ai server benchmark --help
./local-ai server benchmark --name a
# Four simultaneous requests per round at the same input/output shape
./local-ai server benchmark --name a --input-tokens 1024 --output-tokens 256 --concurrency 4 --repeats 3
```

| Option | Meaning and default |
|---|---|
| --name | Instance name, default a; model, port, profile and engine arguments are read automatically |
| --data-dir | Owning data root, following the same defaults as server start |
| --input-tokens | Exact synthetic input length per request, default 1024, positive integer |
| --output-tokens | Exact generated length per request, default 256, positive integer; input plus output must fit the instance context |
| --concurrency | Requests submitted together per round, default 1, range 1–64; requests above the engine sequence limit queue |
| --repeats | Measured rounds, default 3, positive integer; measured request count is repeats times concurrency |
| --warmup-rounds | Unmeasured rounds with the same input/output shape and concurrency, default 1; 0 skips warmup |
| --timeout | Shared deadline for tokenization, warmup and measured requests, default 600 positive seconds; excludes initial Docker/health checks |

Instances listening on 0.0.0.0 or 127.0.0.1 use 127.0.0.1; specific local IPv4 bindings use that IP.
Direct local HTTP bypasses BCM, OpenCode, environment HTTP proxies and external forwarding, without restarting the service.
Only consistent managed instances belonging to the selected data root are accepted. Benchmarks and warmups share an instance lock.
This generates actual GPU inference traffic: use an allocated instance. Regular business traffic is not blocked; avoid other traffic when comparing results.

Metric definitions:

- `first_chunk_seconds`: request start to first nonempty text chunk, an approximation to TTFT. Chunks may contain multiple tokens; this is neither exact first-token timing nor time to a final answer.
- `request_seconds`: complete streaming request duration, including local HTTP, queueing, prefill and generation.
- `request_output_tokens_per_second`: each request's actual output tokens divided by its complete duration, summarized as mean, median and nearest-rank P95; not pure decode throughput.
- `aggregate_output_tokens_per_second`: measured output token total divided by summed measured-round wall time. Concurrent request durations are not added; tokenization, warmup and checks between rounds are excluded.

Latencies also report mean, median and nearest-rank P95. The default three measured samples cannot establish a production P95 SLA.
The tool gets token IDs from vLLM `/tokenize` and sends fixed-length synthetic text completions to `/v1/completions`,
rather than complete chat/tool tasks. EOS is ignored and special tokens retained; output counts include special/reasoning tokens and do not assess answer quality.
Fresh random prefixes reduce prefix-cache reuse, without clearing caches or guaranteeing zero hits; very short inputs may overlap.
Success requires a complete stream ending at the length limit and API usage exactly matching both requested token counts; no character-based estimates are used.

Progress and a brief summary go to stderr; successful stdout is complete JSON, also saved to
`DATA_DIR/instances/a/benchmark-RANDOM.json`, a separate file per run with permissions 0600.
It records program version, execution host, model, complete instance spec/fingerprint, container image ID/start time, warmup and individual request results.
This JSON is the persistent record: the command does not write install.log or change warmup.json, and status does not infer warmup completion from it.
Success exits 0; failure/timeout exits 1; Ctrl+C exits 130, leaving the service running. Failures/cancellation after testing begins save a partial
record without a successful summary, with its path on stderr. Initial configuration/health failures do not produce reports. A stopped/restarted container invalidates the run.

Warmup covers only this shape and cannot guarantee elimination of all JIT. Weight loading is excluded from the summary, but swap/runtime disk reads can still affect results.
Match model/revision, image, input/output lengths, concurrency and other load before comparing. Results measure the deployment, not an independent GPU ranking.
Without a local model only tool logic can be checked; see [validation](validation.md) for GPU acceptance limits.

## Client parameters

client install/export accept --client-dir, defaulting to public assets in INSTALL_ROOT/clients/ARCH. Personal state remains ~/.local/state/local-ai or $XDG_STATE_HOME/local-ai. Select native binaries for BCM's architecture independently of the GPU server.

| Option | Command | Meaning and default |
|---|---|---|
| --binary | client install | Import local OpenCode executable; omit for online installation |
| --seed-cache | client install | Optional offline public cache directory |
| --version | client install | Explicit release; otherwise reuse installed or detect imported version; first online reference 1.19.6 |
| --sha256 | client install | Optional expected checksum from a trusted binary manifest |
| --instructions | install/client install | general (default), bcm (general plus BCM), none (leave rules untouched); applies to client roles only |
| --instructions-language | install/client install | zh (default) or en; template language, not response language |
| --output | client export | Required archive destination; also creates .sha256 |

Choose [installed-environment migration](offline.md#scenario-1-export-an-installed-environment) or [online preparation](offline.md#scenario-2-download-on-an-online-preparation-host); both contain complete destination import examples.

## Chat parameters

| Option | Meaning and default |
|---|---|
| --endpoint URL | Invocation-only reachable HTTP(S) API URL including port and /v1; overrides the optional install default without saving |
| --project | Existing BCM project directory, default current directory |
| --client-dir | Native client asset directory; match installation location |
| --state-dir | Private history/cache/log root, default described above |
| --model | Served API model ID; installed model first, otherwise the catalog default served_name |
| --check | Check connection/model; report ready, actual endpoint, model and log path, then exit |
| --run 'task' | Legacy single prompt, default text; --format json preserves native events; omit for interactive |

On bcm-headnode as alice:

```bash
./local-ai chat --endpoint http://GPU001:18000/v1 --check
./local-ai chat --endpoint http://GPU001:18000/v1 --project /home/alice/project
./local-ai chat --endpoint http://GPU001:18000/v1 --project /home/alice/project --run 'Run hostname and report its output.'
```

For model/image upgrades, validate a separate data directory and instance while retaining the old source, weights and image locks. Avoid forcing a replacement over production weights as a rollback strategy.

One BCM installation can connect to many endpoints; see [examples](../../README.en.md#connect-to-multiple-services-from-one-bcm). Retain the default for matching models or explicitly --model ID and validate compatibility. Mismatches list served IDs without fallback. Endpoint selects inference routing only; resume uses user-local history and original projects.

### Dynamic reasoning variants

On bcm-headnode, press **Ctrl+T** at the interactive prompt and check the displayed variant before sending. The choice applies to the next user message and its model calls; it does not interrupt or rewrite an ongoing response. No session exit, config edit or GPU restart is needed. After initially upgrading, exit the old client and resume the same session as described below to load the variants while retaining history. OpenCode manages remembered selections; explicitly choose `normal` to restore the original behavior.

| Variant | DeepSeek-V4.1-Flash request behavior |
|---|---|
| `normal` | Add no thinking parameters; preserve the original server default |
| `low` | Thinking enabled, effort 25 |
| `high` | Thinking enabled, effort 50 |
| `xhigh` | Thinking enabled, effort 75 |
| `max` | Thinking enabled, effort 100 |
| `none` | Thinking disabled |

Effort is a model hint, not a hard token budget or latency guarantee. Lower effort or disabled thinking can affect complex-task quality. Both `normal` and no selection preserve existing parameters. OpenCode determines cycle order after merging configuration; table order is not promised. Unsupported generic `medium`/`minimal` variants are disabled.

Variants belong to model-level `client.variants`, not GPU engine options. Merge them into a custom complete catalog explicitly; other models do not inherit DeepSeek settings. Change variants in the chat UI. See [validation](validation.md) for native-client acceptance; other versions require separate checks.

Cycling also passes through the native default state with no variant label; it adds no thinking parameters, like normal. Do not declare an explicit default variant: that name conflicts with OpenCode 1.19.5 cycle-wrap state.

## Replace a server and retain sessions

### Routine switching requires no history update

In v1.4.2, local history identity is independent of server addresses and program installation paths. For the same user/state root, saved and ad-hoc --endpoint selections share history. Project paths identify working directories and session ownership; resumption retains the original ID and project. Chat records remain local and the failed server need not be reachable.

On bcm-headnode under the original chat account, assume ses_example belongs to /home/alice/project and GPU002 serves a compatible model:

```bash
# Route the same conversation to GPU002 without changing defaults
./local-ai chat --endpoint http://GPU002:18000/v1 --project /home/alice/project --session ses_example
# To use GPU002 by default, save it and resume the original ID
./local-ai config set endpoint http://GPU002:18000/v1
opencode -s ses_example
```

Substitute the original ID and retain its project path. Ordinary chat requires no history update command.
Model changes require explicit --model ID and tool/context compatibility checks; no model guessing or fallback to another node.
Temporary server KV caches are not transferred, so a replacement may repeat prefill without losing conversation records.
Existing windows retain their connection until reopened. Use another --state-dir for entirely separate history.
Linux accounts provide access isolation; project organization and separate directories within one account do not.

### Find a forgotten old address

```bash
./local-ai client history list
```

The default table shows history ID, session count, local default marker * and recorded endpoints without server calls or conversation bodies.
--state-dir defaults to private user state; --json is off by default and includes full paths, models and errors.
Unknown counts show ? and an error, exiting 1. Empty results exit 0 without creating state. Missing metadata shows unknown; a directory hash cannot recover the URL.
Used addresses appear together; different legacy histories may record the same address, so distinguish counts and IDs. Recorded endpoints are trace metadata, not routing instructions.

### One-time legacy compatibility

v1.4.1 and older keyed histories by endpoint. Upgrade reuses history under the old saved default when present. If the default already points to a replacement and old records are missing, find the old address with history list, then:

```bash
./local-ai config set endpoint http://GPU002:18000/v1
./local-ai client history update-endpoint --old http://GPU001:18000/v1 --new http://GPU002:18000/v1
opencode -s ses_example
```

--old names the previous address and --new the replacement; omitting --new uses the saved endpoint. This updates history associations and selects that local history without editing installation.json; config set saves defaults. The old server need not be online. Later switches among compatible servers need no repeated history update.

| Option | Meaning and default |
|---|---|
| --old URL | Required previous address |
| --new URL | Replacement; saved endpoint by default, required if absent |
| --model ID | Saved model by default, otherwise source model |
| --state-dir DIR | Current user's private state root |
| --dry-run | Off by default; preview without writes or model connections |

JSON reports sessions, history_directory, endpoint, database_copied=false and backup_directory when changed.
Source history must contain sessions; a destination with separate sessions is rejected. Multiple legacy histories are not merged or deleted and remain visible in history list.
Databases, IDs, snapshots and tool outputs stay in place; only metadata changes. A directory name may still hash its original address.
Private endpoint-backups/ supports rollback on caught write failures. Unchanged repeats create no extra backup.
Exit codes: success 0, execution/validation failure 1, argument error 2.

Session lookup uses public OpenCode JSON metadata. Legacy association checks only SQLite session counts read-only, with an old JSON fallback when no database exists. Unknown database formats are rejected.
This does not copy history to another BCM or public offline archives; moving clients requires a separate secure backup of the user's entire private state.

### Resume and terminal clipboard

The first chat invocation (including --check) creates a per-user resume launcher
at `~/.local/bin/opencode` for older resume hints. On interactive exit, copy the displayed local-ai chat --session command. It retains the project and private history path, uses the current saved endpoint for default connections, and includes any temporary endpoint or model override. If needed, run
`export PATH="$HOME/.local/bin:$PATH"` and add it to `~/.profile`.
An existing unrelated opencode executable is preserved; use the explicit entry instead:

```bash
./local-ai chat --endpoint http://GPU001:18000/v1 --project /home/alice/project --session ses_example
./local-ai chat --endpoint http://GPU001:18000/v1 --project /home/alice/project --continue
```

`--session` (`-s`) restores a session; `--continue` (`-c`) resumes the latest for
this project. They are mutually exclusive. The launcher supports `opencode -s ID`,
not the entire native CLI.

The OpenCode prompt uses a steady vertical cursor by default to make the insertion
point easier to see when typing Chinese. The generated `tui.json` sets expanded model reasoning as the default. OpenCode
remembers display choices after applying the default for the first time. Use `/thinking` or press `Ctrl+X` followed by `I` to toggle it.

OpenCode mouse capture, copy on selection and built-in
clipboard copy/read shortcuts are disabled by default. Use terminal selection,
copy and paste, and keyboard navigation; UI mouse clicks and wheel scrolling
are disabled. tmux selection settings remain user-managed. Use `/export` for
long transcripts. Changes apply to new or resumed clients.

### Client versions and offline recovery

Select a release with `client install --version X.Y.Z`, or import a local
executable with --binary. The default download release is a validation reference,
not a runtime version allowlist. Resume uses public `session list --format json`,
not private database tables. An incompatible interface reports the failing
capability; arbitrary future releases may still require adaptation.
Validate upgrades in a separate client directory and temporary history: resume
flags, JSON session metadata, mouse disablement and terminal paste. Exit old
clients and back up history before switching. Downgrades may require restoring
the pre-upgrade history backup after database migrations.

If downloads become unavailable, reuse the local installation, import an existing
binary or restore a client export archive. Archives include executable, public
cache, version manifest and checksums, excluding history and credentials.
See [offline deployment](offline.md).

## Document diagnostics

Normal chat discovers local documents by path; no attachment startup option is required. document doctor reports converter paths and pdf_ready/office_render_ready without installing anything. document read PATH returns tool-result JSON: --mode auto (default), text or render; --start 1, --count 3 (1–5), --offset 0. Failures exit nonzero. Image data may be base64. Setup, supported formats, source labels and limits: [documents](documents.md).

v1.3.7 adds document web URL (--offset=0), fetching HTTP(S) text only, without
a search engine. document video PATH accepts --mode subtitles (default), info or frames.
Frame-only options: --start=0 seconds, --count=3 (1–5), --interval=10 seconds.
Subtitle-only --offset defaults to 0; nondefault options for other modes are rejected.
document doctor additionally reports web_ready, video_sidecar_ready, video_info_ready,
video_frames_ready and video_tool_errors, running FFmpeg/ffprobe version checks.
No new base dependencies; optional FFmpeg is not installed automatically. Startup and local
documents do not request the internet. A failed explicit URL request returns a tool error
without blocking subsequent local calls. See [web/video](documents.md#web-pages-and-local-video-v137).

web_ready indicates stdlib reader availability, not network reachability; diagnostics do not request the internet.

## Program updates

The v2.0.0 updater adds --check (read-only activity scan; exit 3 when not ready) and --allow-active-clients (explicit program-only continuation without signals). Backups include a recovery script, not history. Obtain the new updater first; older helpers may lack these flags. See [activity checks](update.md#check-active-clients-before-updating).

The standalone Python helper scripts/update.py is independent of ./local-ai subcommands. For --root, --version, --archive, --sha256 and --rollback, complete examples, backups and exit codes, use the [update guide](update.md). It never installs images/models/clients or restarts inference. Model/image changes and native OpenCode upgrades remain separate operations.

## Operations and troubleshooting

| Symptom / operation | Action |
|---|---|
| Service not ready | On GPU001 check server status and DATA_DIR/instances/a/server.log, inspect the reported reason or increase start --wait-timeout |
| Image extraction reports missing metadata.db | Follow the [deployment recovery procedure](deployment.md); check runtime storage and workloads before restarting Docker and containerd. File existence immediately after restart is not an acceptance check. |
| BCM cannot connect | Run chat --endpoint http://GPU001:18000/v1 --check; inspect API readiness, DNS, routing, firewall and proxy settings |
| Client cannot see GPUs | Expected on BCM; inspect inference processes with nvidia-smi on GPU001 |
| GPU or port conflict | Check allocations and workloads; choose free resources without stopping unrelated jobs |
| Change GPUs, port or profile | Inspect and stop the instance, explicitly remove its container, then recreate |
| Exit chat | The local client exits; inference remains running |
| Update or roll back | Record Git commit, image digest and model revision; validate a separate instance before switching clients. Switch back to a validated instance/version on failure. |

On GPU001, after confirming a is the instance to replace:

```bash
./local-ai server stop --name a
# Remove only this stopped container; retain weights and host logs
docker rm local-ai-a
./local-ai server start --host 0.0.0.0 --profile b300-tp4 --gpus 0,1,2,3 --name a --port 18000
```

Exit relevant clients before backing up their private state. Never commit history, credentials or raw logs. Server logs are DATA_DIR/instances/NAME/server.log; installation/preparation logs are DATA_DIR/install.log. Client logs live under private services/ID/logs/session-.../. Plan image, weight and user-state backups separately.

Most management commands return JSON. chat returns the client's exit code; single-prompt runs default to readable text; --format json returns native events. Invalid arguments and failures exit nonzero. For a traceback, use ./local-ai --debug GROUP COMMAND OPTIONS.

No automatic load balancing, user quotas, boot startup, cross-host TP or GPU scheduling is provided. Allocate dedicated, available GPU resources before startup. The application does not require a cluster scheduler. See [validation](validation.md) for B300/GB300 evidence and remaining acceptance work.

Select external model recipes with LOCAL_AI_CATALOG; see [compatibility](development.md#model-and-client-compatibility).

## Managed command tasks (v2.0.0)

v2.0.0 includes client job; see [short examples and limits](execution.md). Run on the BCM executing the command, without model requests. All subcommands accept --state-dir (default private user root ~/.local/state/local-ai); data is under execution/. Output is JSON. Exit 0 means the request was processed, 1 means validation/launch failure, 2 means argument error. Querying failed/cancelled jobs still exits 0: inspect state/terminal/exit_code for command success.

| Subcommand | Options and defaults |
|---|---|
| client job start | Required --command passed to /bin/bash -lc on the selected backend; --project defaults to current directory; --session cli; --request-id creates a new key unless supplied for retries; --timeout 3600 positive wall seconds, maximum 604800, including pauses |
| client job list | No required options; current user's newest 100 jobs, with session/project |
| client job status JOB_ID | Required job ID; status, terminal flag and exit code |
| client job output JOB_ID | --offset 0 bytes; --limit 16384, range 1..65536; reuse next_offset until terminal and all_output_delivered=true |
| client job pause JOB_ID | Required ID; asynchronous, confirm with status; individual resume cannot bypass the session gate |
| client job resume JOB_ID | Required ID; asynchronous, confirm with status; individual resume cannot bypass the session gate |
| client job stop JOB_ID | Required ID; asynchronous, confirm with status; individual resume cannot bypass the session gate |
| client job remove JOB_ID | Remove terminal files/logs, retaining the replay-prevention key |
| client job pause-session | Required --session; --project defaults to current directory and must match the original; stop keeps the gate closed until explicit resume-session |
| client job resume-session | Required --session; --project defaults to current directory and must match the original; stop keeps the gate closed until explicit resume-session |
| client job stop-session | Required --session; --project defaults to current directory and must match the original; stop keeps the gate closed until explicit resume-session |

Chat tool local_ai_task exposes start/list/status/output/pause/resume/stop/remove/pause_session/resume_session/stop_session. start requires argv (argument array, no implicit shell) and request_id; cwd defaults to project, timeout as above. job_id identifies task actions; offset/limit match CLI. Client-supplied identity rejects cross-session/project access. Starts still request native Bash permission and external-directory access where needed. Restoring state never automatically replays commands.


## Batch, history portability and doctor (v2.0.0)

[Minimal examples and migration steps](automation.md).

| Entry | Options and defaults |
|---|---|
| chat run [PROMPT] | Positional prompt or --prompt-file PATH; - reads stdin; no prompt plus nonterminal stdin also reads stdin. One UTF-8 source, nonempty, maximum 1 MiB |
| chat --format | text (default) or json native events; applies to legacy --run too. Progress/errors use stderr |
| chat --sync-bash | Keep synchronous native Bash in interactive chat; batch always does so |
| chat --no-task-notifications | Disable completion messages for this invocation |
| client job start | --adapter local (default), ssh, slurm or container; --host SSH target; --remote-project target cwd for SSH/Slurm; --image required for container; repeat --submit-arg for Slurm options; --interactive local PTY only |
| client job adopt | Required --pid process-group leader; --project current directory, --session cli, --timeout 3600, optional --request-id; no stdout reattachment |
| client job input JOB_ID | Required --data UTF-8 text, optional --request-id; explicit newline, 1..16384 bytes |
| client history backup | Required --output new private ZIP; --state-dir private user root |
| client history restore | Required --archive; --client-dir installed native assets, --endpoint saved default (required if unset), optional --select and --project; --state-dir destination private root |
| client history select HISTORY_ID | Select populated imported/existing history; --state-dir private user root |
| client doctor | --state-dir private user root, --client-dir installed assets, --endpoint/--model saved defaults; --check-endpoint opt-in; --limit 20 (1..1000) |

Management output is JSON: exit 0 means processed (inspect issues/state), 1 validation/launch error, 2 argument error. Task failure does not change management exit 0. local_ai_task additionally accepts input/data, interactive, adapter/host/remote_project/image/submit_args; start request_id and input request_id are stable keys. Adoption is explicit CLI only. SSH/Slurm/container controls confirm actual backend state; see [limits](execution.md).


## Check inference load from the client

Run on BCM or another client that can reach the model service. The command reads vLLM's `/metrics` using the saved endpoint by default.

```bash
./local-ai client metrics
./local-ai client metrics --interval 2 --count 5
```

Terminal output defaults to English. Use `--lang zh` for Chinese.

The default is one sample. `--count` accepts a positive integer. `--interval` accepts a positive number of seconds (default 2). Sampling starts immediately and exits after the final attempt.
Use `--endpoint http://GPU001:18000/v1` to select a service for this invocation. If the service uses a load balancer, target one backend directly to compare counters from the same instance.

- Each row shows one snapshot. Waiting is the number of requests awaiting scheduling at that instant. KV usage measures the vLLM cache pool and shows the highest usage when multiple engines report it.
- A sampling run summarizes how often requests were waiting and the highest observed counts. A queue that drains promptly can reflect a short burst. Sustained queueing and new preemptions alongside high KV usage warrant a check of cache capacity.
- Queue time and server time to first token use new observations from the sampling window. The displayed bound comes from the histogram bucket containing the median. Each metric needs at least five observations. Prefix-cache hit rate uses new prefix-query tokens in the window.
- `—` marks a missing metric. Window statistics may be unavailable after a failed sample or a counter reset. Exit codes are 0 for successful sampling, 1 for any failed attempt or invalid configuration, 2 for argument parsing errors, and 130 on Ctrl-C. The command only reads metrics.

## v2.0.1: recovery and compatibility

These additions ship in v2.0.1 and are absent from the original v2.0.0 archive.

| Entry | Behavior |
|---|---|
| client job recover JOB_ID | Existing SSH/Slurm/container task only; verify backend identity, restart a missing controller without resubmission; all standard --state-dir handling applies |
| client job status JOB_ID | controller_running reports local monitoring; terminal_confirmed_at records observed completion, not current network health |
| client job output JOB_ID | Confirmed terminal output may use source=cache; output_cache.complete and cached_output_complete indicate coverage. Partial cache never claims complete output |

recover is also available through local_ai_task with native control permission. It does not unpause tasks, reset deadlines or replay unknown submissions. backend_unverified means retry after investigating connectivity/ownership. A live controller is retained; concurrent recovery starts at most one new monitor. Terminal collection runs asynchronously and may need recover again.

chat run accepts options before/after the prompt, including chat run --format json "Task"; unknown options and multiple positional prompts still fail. -- separates a prompt beginning with a dash. Personal-rule installation reports legacy_copies_removed when changing a file; only exact selected-template copies outside managed blocks/fenced examples are migrated, with a private full backup.

v2.1.3 adds `document setup-pdf`: reuse an available optional pypdf backend or install into a private user venv using pip online. `--wheel-dir DIR` uses local wheels with package-index access disabled. Result JSON uses stdout, progress stderr and full logs use document-tools/install.log under the user state root; failures exit 1. document doctor adds pdf_text_ready/pdf_render_ready/pdf_text_backend; reading never installs. See [PDF fallback](documents.md#v213-optional-pdf-text-backend) for usage and scan limitations.
