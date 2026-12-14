# 使用手册与命令参考

> **v3.0.0** 默认仍为原版 Flash。可运行配方名追加 -1214 即可选择新模型。Rubin 仍仅规划。chat --model 使用计划里的完整服务名。回退前保留旧权重和原端点配置。

v1.4.2 将本地历史与服务器、安装目录解耦，默认和临时 endpoint 都复用所选历史。history list 用于查询旧记录，history update-endpoint 只用于旧版本兼容；日常切换无需更新历史。

## 任务诊断与工作流回归（v1.4.0）

在 BCM 的 /raid/local-ai 使用 v3.0.0；这些功能自 v1.4.0 提供，更早归档不包含。
普通 chat 自动保存私有 run.json、events.jsonl 和 requests.jsonl；
终端会提示本次日志目录。历史部署的旧记录不回填。

```bash
./local-ai client tasks --limit 20
./local-ai client report --run-dir /home/alice/.local/state/local-ai/services/SERVICE/logs/RUN
./local-ai chat --project /home/alice/project --run-timeout 300 --heartbeat 15 --run '检查项目测试并报告结果'
```

`client tasks` 的 --state-dir 默认个人状态根，--limit 默认 20、范围 1–1000。
`client report` 的 --run-dir 必填，指向包含 run.json 的本次日志目录；两者只读，不请求模型。
报告包含原 endpoint、模型、状态、恢复命令数组、工具调用和未完成调用。
恢复前核实文件、作业和外部写操作是否已完成，不自动重放调用；进程退出不等于外部作业结束。

chat 的 --run-timeout 默认 0（无限制），适用所有批处理入口，单位秒；超时清理本地客户端进程组并退出 124。
Ctrl+C 清理该组并退出 130，SIGTERM 清理后退出 143，不撤销已发生的文件或远端操作。--heartbeat 默认 15 秒，0 关闭，仅批处理打印到 stderr。
--direct-api 绕过临时本机 API 观测转发器，保留原生事件和任务记录，适合诊断兼容性；默认启用观测。
转发器仅监听 127.0.0.1 随机端口，退出即关闭；观测地址不改变连接与历史身份，默认历史和临时连接规则见下文。
原生 SDK 依赖和锁文件按客户端身份复用到独立配置目录；冷启动可能初始化依赖，后续会话复用已有材料。不会复制旧会话的连接配置或个人规则。

请求报告直接读取 API usage；cached_tokens 缺失为 null（未知），不从服务端全局命中率推断单次请求缓存。
first_content_seconds 是首个非空文本、reasoning 或工具调用片段的延迟，不是精确 token 时刻。
API 与工具耗时分别累计，可能重叠，不能相加当作任务墙钟时间；无法分离的网络、排队和 prefill 不伪造细分。
latest_input_tokens/context_fraction 仅在 API usage 与模型窗口均已知时可用，不是实时逐 token 测量。

原生自动压缩与 prune 保留；插件为摘要补充目标、约束、证据、决定及未完成操作的交接要求。
交互输入 /handoff 请求只做交接摘要，保留在原生会话历史；不会自动执行后续任务。
摘要仍由模型生成，需要核对事实；不承诺无限上下文或完全不遗忘。
observer_ready=false、malformed_records 或未完成流表示观测缺失，不能将缺失当作零耗时/零调用。
新增诊断元数据不保存提示词、回答正文、工具参数或结果；已有 terminal.log 和原生历史仍可能包含任务内容。
记录仅保存在私有状态，权限受当前账户控制，不上传、导出或提交 Git。

显式执行 `client workflow` 会调用真实模型和本地工具，在全新的 --output 目录中创建隔离项目与历史：

```bash
./local-ai client workflow --endpoint http://GPU001:18000/v1 --client-dir /raid/local-ai/clients/amd64 --case edit-test --output /home/alice/workflow-edit
./local-ai client workflow --endpoint http://GPU001:18000/v1 --case diagnose --output /home/alice/workflow-diagnose
./local-ai client workflow --endpoint http://GPU001:18000/v1 --case resume --output /home/alice/workflow-resume
```

--endpoint 可取安装默认值，--model 取已配置模型或配方默认；--client-dir 按本机架构取默认。
--case 必填，可选 edit-test、diagnose、resume；--output 必填且不得已存在，避免覆盖数据。
--timeout 默认 90 秒，为每轮批处理期限，须大于 0 且不超过 3600；API 就绪检查另计。
检查修复后测试通过且测试未被修改、诊断 JSON 正确、同一会话恢复后文件仅追加一次，并要求观察到工具调用。
result.json 保存正确性与逐轮墙钟耗时，完整事件和 stderr 保留在输出目录；成功退出 0，失败 1，中断 130。
只是一组小型验收，不代表复杂任务质量或生产 SLA。比较版本时固定模型、配方、负载并重复测试，分别保留输出目录。

v1.4.0 支持加载客户端用户的个人工作指令；位置、模板组合及检查方法见 [持久工作指令配置](../templates/opencode/agent-instructions.md)。v1.4.3 起安装支持自动应用模板，聊天启动本身不改个人文件。

全局 `./local-ai --version` 输出项目版本后退出；与 `client install --version` 的客户端版本选择参数不同。

## 从哪里开始

第一次部署先看 [README](../README.md)；本页用于查命令、参数和运行维护。首次先从 GitHub 下载完整程序并解压；解压目录就是安装目录，以下在 /raid/local-ai 执行 ./local-ai。

| 示例对象 | 含义 |
|---|---|
| `GPU001` | GPU 服务节点，负责容器和模型 |
| `bcm-headnode` | BCM 头节点，负责 OpenCode 和本地工具 |
| `alice`、`/home/alice/project` | BCM 登录用户及已存在的项目目录，按实际环境替换 |
| `a`、`18000` | GPU001 上的实例名和模型 API 端口，与主机名区分，端口用于 API |

先查询帮助，无需启动模型：

```bash
./local-ai --help
./local-ai server --help
./local-ai server start --help
./local-ai chat --help
```

通用格式为 `./local-ai 命令组 子命令 参数`；install、prepare、export、profiles 和 chat 没有下级子命令。
每一级都支持 `--help`。全局 `--debug` 必须放在命令组之前，用于错误时显示 Python 调用栈。

## 全部命令

| 命令 | 执行位置 | 作用与结果 |
|---|---|---|
| `config show` | BCM | 查看默认值及配置文件位置 |
| `completion bash` | 任意一端 | 输出 Bash Tab 补全脚本，不改写文件 |
| `config set` | BCM | 仅修改 endpoint/model 默认值，不安装资源 |
| `config unset` | BCM | 清除 endpoint/model 默认值 |
| `install` | 目标主机或准备机 | 就地准备所选角色资源并保存安装设置 |
| `prepare` | 任意架构联网准备机 | 按目标配方准备镜像和模型，不执行目标程序 |
| `export` | 已安装主机或准备机 | 完整离线包及 SHA256，默认 dist/ |
| `profiles` | 任意一端 | 输出配置目录和验证状态，JSON 格式 |
| `server inventory` | GPU001 | 读取本机 CPU 架构及 GPU 型号、UUID、显存 |
| `server plan` | GPU001 | 输出 GPU 选择、引擎参数及 Docker 启动命令；不创建容器 |
| `server start` | GPU001 | 检查资源、启动并等待 API；成功表示已就绪，返回状态与日志位置 |
| `server status` | GPU001 | 明确显示已就绪或尚未就绪；返回原因、监听状态和日志位置 |
| `server warmup` | GPU001 | 对健康的受管实例显式执行有限推理预热，记录进度 |
| `server benchmark` | GPU001 | 经本机 API 预热并测试受管实例，保存性能报告 |
| `server stop` | GPU001 | 停止指定实例，保留权重和宿主机日志 |
| `image pull` | 联网 GPU 准备机 | 拉取固定镜像并记录平台身份 |
| `image export` | Docker 准备机 | 导出镜像归档及配套锁文件 |
| `image import` | 离线 GPU 节点 | 校验归档与锁文件后导入镜像 |
| `model download` | 联网准备机 | 下载固定模型配置、分词器、索引和全部权重分片 |
| `client install` | bcm-headnode | 安装所选版本原生客户端，或导入本地程序 |
| `client export` | BCM 准备机 | 打包客户端与公共缓存，不包含个人历史和凭据 |
| `chat` | bcm-headnode | 连接推理服务，在本机以当前用户权限执行工具 |

server 通过 Docker 运行 vLLM；plan 的 JSON 中 `command` 字段就是将使用的 Docker 参数。
chat 连接指定 API 并启动本机 OpenCode；不是登录容器后再执行你的工具命令。

引擎参数不做任意透传；模型和 vLLM 参数在 profiles.json/profiles.py 中维护。启动后实例目录保存 spec.json、args.json、docker-command.json 和 launch.log，便于核对实际配置。

## Bash 命令补全

v1.3.3 新增此功能。

在 GPU001 或 bcm-headnode 的 Bash 终端、程序目录 /raid/local-ai 中启用：

```bash
eval "$(./local-ai completion bash)"
```

要求 Bash 3.2+，无需额外依赖，当前终端立即生效。输入 `./local-ai ser` 后按 Tab
补全 server；`./local-ai server ` 后按两次 Tab 列出子命令；`./local-ai server start --`
补全参数；`--profile ` 补全配方名，`--project ` 或 `document read ` 补全本地路径
（含空格）。也支持 `--role=client` 这类等号形式。

候选来自当前解析器和配方（含 LOCAL_AI_CATALOG），命令升级后自动跟随。
不探测 GPU、不请求模型 API、不下载，也不创建 install.log。自由文本参数如 endpoint、
GPU 编号、实例名和会话 ID 不自动猜测。仅支持 Bash，不提供 Zsh/Fish 脚本。

如需每次登录启用，可自行将以下一行加入当前用户的 ~/.profile；交互式非登录 Bash
需由自己的启动配置加载它。程序不会自动编辑启动文件，也不会把命令加入 PATH：

```bash
eval "$(/raid/local-ai/local-ai completion bash)"
```

注册 local-ai、./local-ai 和生成脚本时的绝对路径；local-ai 形式须已在 PATH。
目录迁移后更新启动配置中的路径并重新启用。`completion bash` 成功退出 0，标准输出为
Shell 源码（不是 JSON）；配置读取失败时退出 1，错误写标准错误。撤销当前终端的补全：

```bash
complete -r local-ai ./local-ai /raid/local-ai/local-ai
```

## 跨平台资源准备

prepare 在任意 CPU 架构的联网准备机上下载目标 profile 的镜像与模型，不探测 GPU、
不执行目标镜像、不安装客户端，也不修改 installation.json。prepare 自 v1.3.5 提供。完整介质流程见[离线准备](offline.md#场景二从联网环境下载并准备)。

--profile 必填且可重复；--data-dir 指定资源目录，默认程序根；--force 刷新镜像及
固定模型 revision 的元数据。成功输出 prepared=true、started=false，日志为
资源目录/install.log。公开模型由宿主 Python 标准库下载，校验长度与内容标识，
复用完整模型，支持断点续传。规划框架和同目录不同模型 revision 会在准备前拒绝。

```bash
./local-ai prepare --profile gb300-tp4
./local-ai prepare --profile b300-tp4 --profile gb300-tp4
./local-ai export --profile b300-tp4 --profile gb300-tp4
```

export 显式选择已准备的配方。install --role server/both 仍检查本机 CPU，
model download 的原生容器下载路径不变；跨架构准备请使用 prepare。

## 统一安装与完整导出

install 在解压目录中准备资源，不另复制源码。首次默认客户端；--role 可选 server、client、both，后续默认取安装记录。--profile 选择服务端配方；安装不启动 GPU 服务。
--offline 只用本地资源，缺文件或校验失败即停止；--online 允许下载。含 bundle.json 的包默认离线，否则默认在线。--client-version 显式选版，默认复用本地版本；--endpoint 保存 API 地址，后续 chat 可省略。
export 一并打包完整程序、模型、镜像归档、客户端和配方。--output 默认 dist/local-ai.tar，旁边生成 .sha256；--profile 可重复，默认取安装记录；--client-dir 可首次携带旧版客户端；--data-dir 可携带旧数据。包内相对顶层 local-ai/，支持换目录名。
导出排除 dist/、旧实例、日志、运行缓存、Git 元数据、个人历史和凭据。源码在 src/，启动文件为 local-ai，手册在 docs/。公共客户端默认 clients/CPU；个人状态仍由 --state-dir 隔离。安装和导出统一写安装根目录的 install.log。

```bash
cd /raid/local-ai
./local-ai install --role server --profile b300-tp4
./local-ai export
./local-ai export --output dist/local-ai.tar.gz
```

外部模型配方：设置 LOCAL_AI_CATALOG，格式及验收见[开发指南](development.md#模型与客户端兼容性)。

安装时 --model 可指定客户端模型 ID；服务端以 --profile 中的模型为准，两者显式冲突时报错。服务启动、模型下载和聊天默认复用安装记录中的配方及模型；命令行参数仍可覆盖。

BCM 使用 install --role client --endpoint http://GPU001:18000/v1，替代上述 server 安装命令；两台机器各自保存设置。兼容的准备机可用 --role both 准备两端资源。client install/export 是只处理客户端的低级命令，不能替代完整 install/export。

初次安装的 install --endpoint 仅在安装成功后将地址写入安装根目录 installation.json 的 endpoint 字段。不传该参数时保留已有地址；首次安装不会自动发现服务端地址。未保存地址时，chat 必须传 --endpoint；chat --endpoint 只覆盖本次连接，不保存。GPU 安装与 BCM 客户端设置分开配置。

v1.4.3 起 install --role client/both 和 client install 默认应用中文通用模板到运行用户的个人 AGENTS.md；server 角色不应用。--instructions 可选 general（默认）、bcm（通用加 BCM）、none（不创建、修改或删除规则）；--instructions-language 可选 zh（默认）或 en，不决定模型回复语言。使用 sudo 只配置实际运行用户；准备机只打包公共客户端可选 none。已有内容保留，修改前生成权限 0600 的备份；重装更新 local-ai 管理区块，v2.0.1 另执行精确副本迁移，无变化则不写入。将自定义内容放在区块外；原 v2.0.0 不自动清理手工副本；v2.0.1 可迁移精确匹配的所选模板，定制文字保留。符号链接、其他用户文件、损坏标记或写入失败会报错。JSON 的 client.instructions（低级命令为 instructions）报告 path/status/template/language/backup；skipped 仅含 status。退出并恢复 OpenCode 后使用新规则，详见[配置与恢复](../templates/opencode/agent-instructions.md)。

## 配置客户端默认值

config show 显示配置文件路径及已配置的 endpoint/model；config set KEY VALUE 修改一项默认值；config unset KEY 清除该项。KEY 只允许 endpoint 或 model。它们不安装、不下载、不请求 API，也不创建 install.log。

在 BCM 的 /raid/local-ai 执行：

```bash
./local-ai config show
./local-ai config set endpoint http://GPU001:18000/v1
./local-ai config set model DeepSeek-V4.1-Flash
```

更换长期默认节点时替换 config set endpoint 的 URL。清除默认值用 config unset endpoint 或 config unset model。清除地址后 chat 必须带 --endpoint；清除模型后回退到配方默认模型。show 中 null 表示未显式配置。

也可直接编辑现有 /raid/local-ai/installation.json 的 endpoint/model 字段，保留其他字段和合法 JSON；下一次命令读取新值。config set 会校验 URL/模型并保留安装元数据。config show 显示绝对路径，数据目录覆盖不改变配置文件位置。该安装目录使用者共享默认值，修改受文件权限控制；个人历史仍各自保留。

## 本地复用与安装日志

准备命令默认先检查本地：镜像的平台及固定摘要匹配，就不访问仓库；模型配置、分词器、
索引和所有分片完整，就不联网下载。模型检查包含 safetensors 长度与偏移检查，不等同于逐文件 SHA256。
带有 model.lock.json 时核对仓库和 revision；缺锁则明确返回 revision_verified=false，不伪造已验证状态；
锁文件版本冲突或权重截断直接报错。离线包首次安装按 bundle.json 中的逐文件 SHA256 验收完整内容。

`image pull --force` 显式联系镜像仓库；`model download --force` 从固定 revision 强制重新下载，
可能重新传输完整权重。普通重复执行不需要加它。

install/export 默认写安装根目录的 install.log；低级 image/model/server 操作写数据目录/install.log，client install 写客户端程序目录/install.log。每次操作有独立 ID，记录时间、主机、版本、参数、
真实命令、实时输出、耗时、退出码、完整异常；长命令每 15 秒报告存活和输出字节数。
标准输出仍保留 JSON，进度提示写到标准错误。只读查询与 plan 不创建日志。

本地镜像不存在属于正常探测结果，随后自动拉取；Docker 服务、权限或存储检查错误直接报告。失败命令的错误摘要显示在终端标准错误，长输出保留末五行并缩短单行；完整输出仍在安装日志中。镜像拉取失败还会在最终异常中保留 Docker 的错误正文。

需要固定日志位置时，将全局参数放在命令组之前：

```bash
./local-ai --install-log /raid/local-ai/install.log image pull --profile b300-tp4
```

两端若可写同一个共享目录，可指定相同 `--install-log` 路径，集中到同一个安装日志。
模型加载后的持续运行日志仍在 instances/实例名/server.log；聊天历史和会话日志独立保留，
不会混进安装记录。

## 服务端参数

v1.3.4 另含 gb200-tp4 候选和 rubin-tp2-framework；两者都没有实机验收。
`server plan` 的 `deployable` 只表示配方是否完整，可生成执行命令，不表示硬件已验证。
框架计划成功仍退出 0，但 `deployable=false`、`command=null`、`spec.args=null`，
`blockers` 列出未解决字段。选择框架执行安装 server/both、启动、镜像/模型准备或资源
导出时退出 1，在日志和资源操作前拒绝。CPU 示例与限制见[GB200 与 Rubin](gb200-rubin.md)。

| 参数 | 适用命令 | 含义与默认值 |
|---|---|---|
| `--data-dir` | server 的 plan/start/status/stop/warmup/benchmark；image；model download | 运行数据根目录；先取 LOCAL_AI_DATA_DIR，未设置则为程序所在的解压目录。status 实际按实例名查询。 |
| `--profile` | plan/start、image、model download | 硬件与引擎配置。image 必填；plan/start/model 优先取已安装配方，未安装时默认 b300-tp4。 |
| `--gpus` | plan/start | 必填，逗号分隔的本机 GPU 编号或完整 UUID；数量匹配配置 |
| `--name` | plan/start/status/stop/warmup/benchmark | 实例名，默认 a；须以小写字母开头，仅含小写字母、数字和连字符，最长 32 字符 |
| `--host` | plan/start | IPv4 监听地址，默认 127.0.0.1；0.0.0.0 监听所有 IPv4 网卡，也可指定本机 IP；不接受主机名或 IPv6 |
| `--port` | plan/start | 模型 API 端口，默认 18000，允许 1024–65535 |
| `--wait-timeout` | 仅 start | 等待 API 就绪的秒数，默认 600，须大于 0；超时退出 1，保留容器 |
| `--warmup` | 仅 start | API 就绪后显式执行真实推理预热，默认关闭 |
| `--warmup-timeout` | 仅 start | 预热阶段独立期限，默认 600 秒，须为正数；配合 --warmup |
| `--timeout` | warmup（benchmark 见下节）| 预热总期限，默认 600 秒，须为正数 |
| `--input-tokens` | warmup（benchmark 见下节）| 逗号分隔正整数，精确输入长度；默认取上下文允许的 1024,8192,32768 |
| `--concurrency` | warmup（benchmark 见下节）| 逗号分隔正整数，并发请求数；默认 1,2,4,8，各自不超过两倍 max-num-seqs |
| `--output-tokens` | warmup（benchmark 见下节）| 输出长度，默认 256，须为正整数且输入加输出不超过上下文 |
| `--repeats` | warmup（benchmark 见下节）| 每组输入长度与并发的轮数，默认 2，须为正整数 |
| `--inventory` | 仅 plan | 从 JSON 测试清单生成计划，代替实时硬件发现；start 不接受 |
| `--output` | image export | 必填，导出镜像的归档路径 |
| `--archive`、`--lock` | image import | 均必填，镜像归档及其配套 .lock.json 路径 |

B200 四卡可选 b200-tp4-cpu（CPU Engram）或 b200-tp4（GPU Engram），两者均已实机验证；保护值、覆盖范围和操作见[部署指南](deployment.zh-CN.md#b200-四卡已实机验证)。

RTX 6000D 使用独立 `rtx6000d-tp8`：八卡、CPU Engram、32K、单序列、仅文本；BCM 显式指定 `--model DeepSeek-V4.1-Flash-SM120`。资源保护值、完整部署命令和有限验收范围见 [RTX 6000D](rtx6000d.md)。

TP 表示张量并行：b300-tp4 在同一主机上使用 4 张 B300；GB300 配置及验证限制见[部署指南](deployment.zh-CN.md)。
默认程序和数据都在解压目录（示例 /raid/local-ai）；--data-dir 可覆盖数据位置，不同命令不会继承前一次的参数。下载、计划、启动和停止须使用同一数据根目录。

例如在 GPU001 上预览、启动和查询：

```bash
./local-ai server plan --host 0.0.0.0 --profile b300-tp4 --gpus 0,1,2,3 --name a --port 18000
./local-ai server start --host 0.0.0.0 --profile b300-tp4 --gpus 0,1,2,3 --name a --port 18000
./local-ai server status --name a
```

plan 不预留 GPU，也不检查当前端口/GPU 进程占用；start 才检查实时占用。
start 默认等待 API 就绪，最多 600 秒，成功退出 0 表示检查时已就绪；可用 --wait-timeout 调整。
等待期间直接提示“服务尚未就绪（NOT READY）”，日志持续显示加载、编译和预热。
status 立即检查，已就绪退出 0，尚未就绪或检查失败退出 1；查询只读，不写日志。

监听地址影响引擎参数、实例身份和启动前端口检查；plan 不探测地址是否属于本机。
默认回环实例保持兼容；已有实例更改 --host 须显式停止、移除容器并重建。
绑定 0.0.0.0 时健康地址使用 127.0.0.1；绑定具体 IP 时使用该 IP。
管理中的实例仍保守地独占同一 API 端口，不支持按不同网卡复用端口。
客户端仅连接 --endpoint 指定的 API。需要转发时由管理员配置 nginx/frp 等外部工具。
当前不配置 API key/HTTPS，应限制可信网络访问。完整操作见 [README](../README.md)。

启动开始时直接显示运行日志、tail -f 和 status 查询命令。API 健康成功后，终端和实例
server.log 都会出现带时间戳的“服务已就绪（READY）”。端口开放本身不是就绪条件；
容器停止或 HTTP 503 均为未就绪。首次编译可能耗时数分钟，旧 READY 日志只代表当时状态。

等待超时返回 1，并明确写入 NOT READY 和原因；容器不会停止。容器退出会写入 FAILED；
Ctrl+C 中断等待返回 130，也不会停止容器。中断后用 status 查询，或用相同参数重新执行
start 继续等待并记录 READY；匹配的运行中实例不会重启。
status 的人类可读提示写标准错误，标准输出保留 ready/listening/health/log 等 JSON 字段。
当前状态不从日志推断，以实际容器和 API 检查为准。

server warmup --name a 只处理所选数据根目录中运行且健康的受管实例，使用其保存的 spec.json/args.json，不改变配方。start --warmup 在 API 就绪后执行相同步骤。失败或超时退出 1，中断退出 130，均保留容器。status 将 warmup 与 API 就绪分开报告，不生成请求。日志与有限覆盖范围示例见[DSpark 与预热](deployment.zh-CN.md#单用户-dspark-与显式预热)。

## 本机性能测试

`server benchmark` 自 v1.4.0 提供。
在运行模型的 GPU001 上，以有 Docker 和实例目录读写权限的账户，从 /raid/local-ai 执行。
前提是实例 a 已启动且 API 健康，不需要安装 BCM 客户端或额外 Python 包：

```bash
./local-ai server benchmark --help
./local-ai server benchmark --name a
# 同一输入输出规模的四并发测试，每轮四个请求
./local-ai server benchmark --name a --input-tokens 1024 --output-tokens 256 --concurrency 4 --repeats 3
```

| 参数 | 含义与默认值 |
|---|---|
| --name | 实例名，默认 a；自动读取模型、端口、配方和引擎参数 |
| --data-dir | 实例所属数据根目录，默认规则同 server start |
| --input-tokens | 每个请求的精确合成输入长度，默认 1024，正整数 |
| --output-tokens | 每个请求的精确生成长度，默认 256，正整数；输入加输出不得超过实例上下文 |
| --concurrency | 每轮同时提交的请求数，默认 1，范围 1–64；超过引擎活动序列数会排队 |
| --repeats | 正式测试轮数，默认 3，正整数；正式请求总数为轮数乘以并发 |
| --warmup-rounds | 同样输入输出长度和并发的预热轮数，默认 1；0 跳过预热 |
| --timeout | 分词、预热和正式请求的共同期限，默认 600 秒，正整数；不包含前置 Docker/健康检查 |

实例监听 0.0.0.0 或 127.0.0.1 时连接 127.0.0.1；只监听具体本机 IPv4 时使用该 IP。
直接使用本机 HTTP，不经过 BCM、OpenCode、环境 HTTP 代理或外部转发，不重启服务。
只接受所选数据目录拥有且配置一致的受管实例；与同一实例的 benchmark/warmup 互斥。
会生成真实 GPU 推理负载，请在有使用权的实例上执行；工具不阻止普通业务请求，比较时应避免其他流量。

输出口径：

- `first_chunk_seconds`：请求开始到首个非空文本片段的时间，近似 TTFT；流式片段可含多个 token，不能当作精确首 token 或最终答案延迟。
- `request_seconds`：完整流式请求耗时，包括本机 HTTP、排队、预填充和生成。
- `request_output_tokens_per_second`：每个请求的实际输出 token 数除以完整请求时间，报告均值、中位数和最近秩 P95；不是纯解码速度。
- `aggregate_output_tokens_per_second`：正式请求输出总 token 数除以各正式轮墙钟时间之和；并发请求时间不相加，不含分词、预热和轮间检查。

延迟也报告均值、中位数和最近秩 P95；默认只有三个正式样本，P95 不能用作生产 SLA。
测试通过 vLLM `/tokenize` 获取 token ID，再请求 `/v1/completions`，使用固定长度的合成文本补全，
不是完整聊天或工具任务。忽略 EOS、保留特殊 token，输出统计包含特殊/思考 token，不评价答案质量。
每次请求使用随机前缀以减少前缀缓存复用，但不清空缓存，也不保证完全无命中；短输入尤其可能重合。
只有流正常结束、结束原因为长度限制且 API usage 与输入输出数量精确一致时才算成功，不按字符数估算。

进度与简要结果写 stderr；成功 stdout 为完整 JSON，并自动保存到
`DATA_DIR/instances/a/benchmark-随机标识.json`，每次独立文件，权限 0600。
记录包含程序版本、执行主机、模型、实例完整配置及摘要、容器镜像 ID/启动时间、预热和逐请求结果。
本命令的持久记录为该 JSON，不写 install.log 或修改 warmup.json；status 不据此宣称已预热。
成功退出 0；失败/超时退出 1，Ctrl+C 退出 130，保留服务。开始测试后的失败/取消会保存不含成功汇总的
部分记录，路径写 stderr；前置配置/健康检查失败时不生成报告。测试中容器停止或重启会使本次结果失败。

预热仅覆盖本次形状，不能保证消除全部 JIT；权重加载不计入性能汇总，swap 或运行期读盘仍会影响结果。
固定模型/revision、镜像、输入输出、并发和其他负载再作比较；结果衡量整套部署，不能作为显卡独立排名。
本地没有模型时只能验证工具逻辑，GPU 性能验收另见[验证记录](validation.md)。

## 客户端参数

client install/export 均接受 `--client-dir`，默认是安装根目录下的 `clients/本机架构/`，存放公共程序。个人状态与程序目录分开。
状态根目录默认 `~/.local/state/local-ai`；设置 XDG_STATE_HOME 时则为 `$XDG_STATE_HOME/local-ai`。

| 参数 | 适用命令 | 含义与默认值 |
|---|---|---|
| `--binary` | client install | 导入本地 OpenCode 程序；省略则在线下载 |
| `--seed-cache` | client install | 导入离线公共缓存目录；可选 |
| `--version` | client install | 显式选择版本；省略时复用安装或识别导入程序；首次在线下载参考版本 1.19.6 |
| `--sha256` | client install | 本地导入程序的预期 SHA256；可选，来自可信材料清单 |
| `--instructions` | install/client install | general（默认）/bcm（通用加 BCM）/none（不改个人规则）；仅客户端角色应用 |
| `--instructions-language` | install/client install | zh（默认）/en；模板语言，不决定回复语言 |
| `--output` | client export | 必填，客户端归档输出路径；同时生成 .sha256 |

离线步骤按[已有安装导出](offline.md#场景一从已安装环境导出并迁移)或[联网准备](offline.md#场景二从联网环境下载并准备)选择；两条路线都包含目标端导入示例。CPU 架构按 BCM 本机选择，与 GPU 服务端独立。

## chat 参数

| 参数 | 含义与默认值 |
|---|---|
| `--endpoint URL` | 本次连接的 HTTP(S) 模型 API 地址，包含端口与 /v1；覆盖可选的安装默认值，不写回设置 |
| `--project` | BCM 上已存在的工作目录，默认当前目录 |
| `--client-dir` | 原生客户端目录，须与安装位置一致 |
| `--state-dir` | 私有历史、缓存和会话日志根目录，默认见上节 |
| `--model` | API 中的服务模型 ID，默认取安装记录，未配置时读取配方的 served_name |
| `--check` | 只检查连接和模型可用性，输出 ready、实际 endpoint、model 与日志位置后退出 |
| `--run '任务'` | 旧入口，单次任务默认 text；--format json 保留原生事件；不加则交互 |

在 bcm-headnode 上以 alice 执行：

```bash
# 可选：只检查 API 连接和模型就绪
./local-ai chat --endpoint http://GPU001:18000/v1 --check

# 进入 BCM 本地项目，开始交互会话
./local-ai chat --endpoint http://GPU001:18000/v1 --project /home/alice/project

# 只执行一个任务；工具仍在 bcm-headnode 执行
./local-ai chat --endpoint http://GPU001:18000/v1 --project /home/alice/project --run '请执行 hostname 并报告结果。'
```

升级模型或镜像时，使用独立的数据目录和实例进行验收，保留旧源码、权重和镜像锁。不要在原生产数据目录中强制覆盖权重后再尝试回退。

一套 BCM 安装可连接多个 endpoint，见[多服务示例](../README.md#从同一个-bcm-连接多个服务)。模型相同沿用默认模型，其他模型显式 chat --model ID 并自行验证兼容性；不匹配列出服务 ID，不静默回退。endpoint 只决定本次推理路由；恢复参数使用当前用户的本地历史并保留原项目。

### 动态思考档位

在 bcm-headnode 的交互聊天输入区按 **Ctrl+T** 循环切换，确认界面显示的档位后再发送消息。作用于下一条用户消息及其模型调用；不会中断或改写正在生成的回答。无须退出会话、编辑配置或重启 GPU 服务。初次升级需退出旧客户端，再按下节方法恢复原会话，聊天历史保留。OpenCode 管理已选档位的记忆；需要回到原有行为时选 `normal`。

| 档位 | DeepSeek-V4.1-Flash 请求行为 |
|---|---|
| `normal` | 不附加思考参数，沿用原有服务端默认行为 |
| `low` | 开启思考，强度 25 |
| `high` | 开启思考，强度 50 |
| `xhigh` | 开启思考，强度 75 |
| `max` | 开启思考，强度 100 |
| `none` | 关闭思考 |

强度是模型提示，不是固定 token 上限或耗时保证；降低强度或关闭思考可能影响复杂任务质量。`normal` 与未选择档位都不强制改变原参数。原生界面的循环顺序由 OpenCode 合并配置后决定，不承诺与表格顺序一致。已禁用该模型不支持的通用 `medium`/`minimal` 档位。

这些档位定义在模型配方的 `client.variants`，不是 GPU profile 的引擎选项；自定义完整 catalog 须自行合并。其他模型不自动继承 DeepSeek 参数。调整在聊天界面完成。原生客户端验收见[验证记录](validation.md)，其他客户端版本需另行检查。

循环中还会经过一个不显示档位名称的原生默认状态，与 normal 同样不附加思考参数。不要在自定义配方中显式声明 default 档位；该名称与 OpenCode 1.19.5 的循环回绕内部值冲突。

## 更换服务器并保留会话

### 日常切换：无需更新历史

v1.4.2 的本地历史身份与服务器地址、程序安装目录无关。同一用户使用同一私有状态根时，默认 endpoint 与临时 --endpoint 都沿用同一份历史。项目路径用于定位工作目录和会话归属；恢复时保留原会话 ID 与原项目。服务器无需保存聊天记录，也不需要旧服务器在线。

在 bcm-headnode 以原聊天用户执行。假设原会话 ID 为 ses_example、项目为 /home/alice/project，GPU002 已提供兼容模型服务：

```bash
# 本次把同一会话交给 GPU002，默认配置不变
./local-ai chat --endpoint http://GPU002:18000/v1 --project /home/alice/project --session ses_example
# 如需以后都默认使用 GPU002，保存地址后按原 ID 恢复
./local-ai config set endpoint http://GPU002:18000/v1
opencode -s ses_example
```

将 ses_example 替换为原 ID，项目路径保持原值。普通 chat 无需先运行历史更新命令。
更换模型时显式 --model ID，并验证工具调用及上下文兼容性；不会自动猜测模型或切换到其他节点。
服务器临时 KV 缓存不迁移，换服务器可能需要重新 prefill；这不影响本地对话记录。
已打开窗口保留原连接配置，退出后再恢复。需要完全独立历史时显式指定另一个 --state-dir。
用户账户提供权限隔离；同一账户内按项目组织会话和使用不同目录不构成权限隔离。

### 查询旧地址

```bash
./local-ai client history list
```

默认表格列出历史 ID、会话数量、本地默认历史标记 * 和记录过的 endpoint，不连接服务器或读取对话正文。
--state-dir 默认用户私有状态根；--json 默认关闭，启用后还显示完整历史目录、模型和错误。
未知数量显示 ? 和错误，退出 1；无记录退出 0 且不创建状态。缺失连接元数据时地址显示 unknown，不能从目录摘要反推 URL。
同一历史使用过的地址合并显示；旧版本不同历史可能记录相同地址，应结合数量和历史 ID 区分。记录过的 endpoint 只用于追踪，不决定当前推理去向。

### 旧版本历史兼容：只需处理一次

v1.4.1 及更早版本按 endpoint 保存历史。升级会复用旧默认地址下已有记录；若默认地址已经改为新服务器而旧历史没有出现，先用 history list 找到旧地址，再执行：

```bash
./local-ai config set endpoint http://GPU002:18000/v1
./local-ai client history update-endpoint --old http://GPU001:18000/v1 --new http://GPU002:18000/v1
opencode -s ses_example
```

--old 是旧地址，--new 是新地址；省略 --new 时使用当前保存的 endpoint。此命令更新历史连接关联并选择这份本地历史，不修改 installation.json；默认地址由 config set 保存。无需旧服务器在线。关联完成后，日常任意切换兼容服务器都不再需要重复更新。

| 参数 | 含义与默认值 |
|---|---|
| --old URL | 必填，旧服务地址 |
| --new URL | 新地址，默认当前保存的 endpoint；未配置时必填 |
| --model ID | 默认已保存 model，否则保留源连接模型 |
| --state-dir DIR | 默认当前用户私有状态根 |
| --dry-run | 默认关闭；预览，不写文件、不连接模型 |

JSON 输出 sessions、history_directory、endpoint、database_copied=false；实际修改时还输出 backup_directory。
源历史必须有会话；目标已有另一套会话时拒绝覆盖。旧版多套历史不自动合并或删除，仍可通过 history list 查看。
数据库、ID、快照和工具输出留在原位，只更新连接元数据；旧目录名仍可能是地址摘要。
endpoint-backups/ 私有备份支持捕获写入失败时回滚；重复操作无变化时不创建额外备份。
成功退出 0，执行或校验失败退出 1，参数错误退出 2。

会话定位使用 OpenCode 公开 JSON 接口；旧历史关联前只读检查 SQLite session 数量，无数据库时兼容旧 JSON 存储。未知数据库格式拒绝修改。
本功能不复制历史到其他 BCM，也不把历史放入公共离线包；迁移客户端机器需另外安全备份整个用户私有状态。

### 恢复会话与终端复制

首次运行 chat（包括 --check）会在 `~/.local/bin/opencode` 创建当前用户的恢复入口。
交互聊天退出时，优先复制屏幕提示中的 local-ai chat --session 命令。命令保留本次的项目和私有历史路径；默认连接使用当前保存的 endpoint，临时覆盖的连接或模型会随命令显示。旧的 opencode -s 入口仍可恢复历史提示中的会话。
若该目录不在 PATH，按提示执行 `export PATH="$HOME/.local/bin:$PATH"`，并按需加入 `~/.profile`。
不会覆盖已有的其他 opencode 程序；有名称冲突时使用下面的显式入口：

```bash
./local-ai chat --endpoint http://GPU001:18000/v1 --project /home/alice/project --session ses_example
./local-ai chat --endpoint http://GPU001:18000/v1 --project /home/alice/project --continue
```

`--session`（`-s`）恢复指定会话，`--continue`（`-c`）继续本项目最近会话，二者互斥。
自动恢复入口只负责 `opencode -s ID`，不是全套原生 CLI 的替代品。
OpenCode 输入框默认使用不闪烁的细竖线光标，方便输入中文时看清插入位置。
local-ai 在生成的 `tui.json` 中设置默认展开模型返回的思考内容，首次应用后会记住你的选择。用 `/thinking` 或 `Ctrl+X` 后按 `I` 切换。

默认关闭 OpenCode 鼠标捕获、选中自动复制和内置复制/剪贴板读取快捷键，让终端处理文本选取与复制粘贴。
代价是界面内鼠标点击和滚轮操作停用；继续使用键盘导航，粘贴使用终端自己的快捷键。
tmux 自身的选取设置仍由用户管理；长对话可用 `/export` 导出。
新开或恢复会话后生效，不必重启推理服务。

### 客户端版本与离线恢复

客户端版本可以通过 `client install --version X.Y.Z` 选择，也可用 `--binary` 导入现有程序。
默认下载版本是验收参考，不是运行时版本白名单；程序不因版本号不同拒绝运行。
会话定位调用公开的 `session list --format json`，不读取 OpenCode 私有数据库表结构。
接口不兼容时明确报告失败的能力；不能保证任意未来版本无需适配。
升级应在独立客户端目录和临时历史中检查恢复参数、JSON 会话列表、鼠标关闭与终端粘贴，
再退出旧客户端、备份原历史并切换。旧版本不一定能读取新版本迁移后的数据库，回退应恢复升级前备份。

下载源不可用时可复用完整本地安装、导入本地程序，或使用 `client export` 的离线包；
包中包含客户端、公共缓存、版本清单及校验值，不含聊天历史或凭据。导入步骤见[离线部署](offline.md)。

## 文档读取自检

正常聊天直接指定文件或目录，不需要附件启动参数。document doctor 只检查转换器路径及 pdf_ready/office_render_ready，不安装软件。document read PATH 返回工具结果 JSON；--mode 可选 auto（默认）、text、render；--start 默认 1，--count 默认 3（允许 1–5），--offset 默认 0。失败退出非零，图片可能包含 base64。依赖安装、格式范围、出处与读取边界见[富文档指南](documents.md)。

v1.3.7 新增 document web URL（--offset 默认 0），仅按请求读取 HTTP(S) 正文，
不提供搜索引擎。document video PATH 的 --mode 默认为 subtitles，可选 info、frames。
frames 的 --start 默认 0 秒、--count 默认 3（1–5）、--interval 默认 10 秒；
subtitles 的 --offset 默认 0。其余模式不接受这些非默认参数。document doctor
额外报告 web_ready、video_sidecar_ready、video_info_ready、video_frames_ready
和 video_tool_errors；FFmpeg/ffprobe 会实际执行版本检查。基础客户端无新增依赖，
FFmpeg 可选，不会自动安装。启动与本地文档处理不请求外网，指定 URL 的请求失败会
返回工具错误，不阻断后续本地工具调用。完整示例见[网页与视频](documents.md#网页与本地视频v137)。

web_ready 仅表示标准库网页读取可用，不代表当前网络连通；自检不会请求外网。

## 程序更新

v2.0.0 更新器包含 --check（只读活动检测，未就绪退出 3）与 --allow-active-clients（显式允许带活动会话更新程序，不停止进程）；程序备份含独立回退脚本，不包含聊天历史。旧脚本若无这些选项，先取得目标版本更新器。详见[活动检查](update.md#升级前检查活动客户端)。

独立 Python 脚本 scripts/update.py 不属于 ./local-ai 子命令。--root、--version、--archive、--sha256、--rollback 的含义、完整示例、备份和退出码统一见[更新指南](update.md)。它不准备镜像、模型或客户端，也不重启推理服务；更换模型/镜像与升级原生 OpenCode 是独立操作。

## 运行维护与排障

| 现象 / 操作 | 检查方法 |
|---|---|
| 镜像解包提示 metadata.db 不存在 | 按[部署指南](deployment.zh-CN.md)检查 Docker/containerd 存储；确认任务影响后恢复服务，不能仅重启 Docker 或根据数据库文件是否立即出现判断恢复。 |
| GPU 服务未就绪 | 在 GPU001 查询 server status，查看提示原因和 instances/a/server.log；必要时增加 start 的 --wait-timeout |
| BCM 无法连接 | 用 chat --endpoint http://GPU001:18000/v1 --check 检查 API；核对服务就绪、DNS、路由、防火墙和代理设置 |
| 客户端看不到 GPU | 工具在 BCM 执行属预期行为；在 GPU001 用 nvidia-smi 检查推理进程 |
| GPU/端口冲突 | 核对分配与现有作业，选空闲设备/端口；不要停止无关任务 |
| 更换 GPU、端口或配置 | 先检查并停止实例，显式移除对应容器，再按新配置重建 |
| 退出聊天 | 本机客户端退出；GPU 推理服务继续运行 |
| 更新或回退 | 固定并记录 Git 提交、镜像摘要和模型 revision；在独立实例验收后再切换客户端。失败时切回已验证实例/版本。 |

停止与重建示例，在 GPU001 执行；先确认实例 a 正是要替换的服务：

```bash
./local-ai server stop --name a
# 仅移除已停止的实例容器；权重和宿主机日志保留
docker rm local-ai-a
./local-ai server start --host 0.0.0.0 --profile b300-tp4 --gpus 0,1,2,3 --name a --port 18000
```

备份用户状态前退出相关客户端；不要将历史、凭据或原始日志提交 Git。
服务端完整日志在 `数据目录/instances/实例名/server.log`，安装与准备过程集中在 `数据目录/install.log`。
客户端完整会话日志在私有 `services/服务ID/logs/session-.../`。镜像、模型权重和用户状态需要分别规划备份。

多数管理命令输出 JSON；chat 单次运行默认可读文本，--format json 输出原生事件，通常沿用客户端退出码；超时 124、Ctrl+C 130、SIGTERM 143。
参数错误或执行失败返回非零退出码。需要调用栈时，使用 `./local-ai --debug 命令组 子命令 ...`。

本项目没有自动负载均衡、用户配额、开机自启、跨主机 TP 或自动 GPU 调度；启动前确认设备可用并取得使用权；项目不依赖集群调度系统。
B300 与 GB300 的实际验收范围见[验证记录](validation.md)，不能用 CPU 测试代替硬件验证。


---

[English version](en/commands.md)

## 托管命令任务（v2.0.0）

v2.0.0 包含 client job；[最短示例与限制](execution.md)。在执行命令的 BCM 本机运行，不调用模型；默认私有用户状态根 ~/.local/state/local-ai，所有子命令可用 --state-dir 指定，实际写入其 execution/。JSON 输出；请求处理成功退出 0、校验/执行入口错误 1、参数错误 2。查询得到 failed/cancelled 等任务状态仍为退出 0；命令结果看 state/terminal/exit_code。

| 子命令 | 参数与默认值 |
|---|---|
| client job start | --command 必填，显式交给所选后端的 /bin/bash -lc；--project 默认当前目录；--session 默认 cli；--request-id 默认新操作键，重试应复用指定键；--timeout 默认 3600，正数且不超过 604800 秒，含暂停 |
| client job list | 无必填参数，列出当前用户最多 100 条任务，按创建时间倒序，包含 session/project |
| client job status JOB_ID | 必填任务 ID，返回状态、终态标志和退出码 |
| client job output JOB_ID | --offset 默认 0 字节，--limit 默认 16384、范围 1..65536；按 next_offset 读到终态且 all_output_delivered=true |
| client job pause JOB_ID | 必填任务 ID；异步控制后查询 status 确认；会话暂停时不能用单任务 resume 绕过 |
| client job resume JOB_ID | 必填任务 ID；异步控制后查询 status 确认；会话暂停时不能用单任务 resume 绕过 |
| client job stop JOB_ID | 必填任务 ID；异步控制后查询 status 确认；会话暂停时不能用单任务 resume 绕过 |
| client job remove JOB_ID | 只删除终态任务及其日志，保留防重放键 |
| client job pause-session | --session 必填；--project 默认当前目录，需匹配原路径；stop 保持工具入口关闭，继续需显式 resume-session |
| client job resume-session | --session 必填；--project 默认当前目录，需匹配原路径；stop 保持工具入口关闭，继续需显式 resume-session |
| client job stop-session | --session 必填；--project 默认当前目录，需匹配原路径；stop 保持工具入口关闭，继续需显式 resume-session |

聊天工具名 local_ai_task，使用 start/list/status/output/pause/resume/stop/remove/pause_session/resume_session/stop_session。start 的 argv 为参数数组，没有隐式 Shell，request_id 必填；cwd 默认项目、timeout 同上。job_id 用于单任务动作；offset/limit 同 CLI。身份由客户端提供，拒绝跨会话/项目。启动仍调用原生 Bash 权限，外部目录需要原生授权。配置/状态恢复不自动重放命令。


## 批处理、历史迁移与 doctor（v2.0.0）

[最短示例与迁移步骤](automation.md)。

| 入口 | 参数和默认值 |
|---|---|
| chat run [PROMPT] | 位置提示词或 --prompt-file PATH；- 读 stdin；无提示词且 stdin 非终端也读取；单个 UTF-8 来源，非空，最多 1 MiB |
| chat --format | text（默认）或 json 原生事件；旧 --run 也适用；进度/错误写 stderr |
| chat --sync-bash | 交互聊天保留原生同步 Bash；批处理始终如此 |
| chat --no-task-notifications | 关闭本次聊天的完成通知 |
| client job start | --adapter 默认 local，可选 ssh/slurm/container；--host 为 SSH 目标；--remote-project 是 SSH/Slurm 目标目录；容器必填 --image；Slurm 可重复 --submit-arg；--interactive 仅本机 PTY |
| client job adopt | 必填 --pid 独立进程组组长；--project 当前目录、--session cli、--timeout 3600、可选 --request-id；不重接输出 |
| client job input JOB_ID | 必填 --data UTF-8 文本，可选 --request-id；显式换行，每次 1..16384 字节 |
| client history backup | 必填 --output 新私有 ZIP；--state-dir 私有用户状态根 |
| client history restore | 必填 --archive；--client-dir 已安装客户端、--endpoint 默认配置地址（未配置则必填）、可选 --select/--project；--state-dir 目标状态根 |
| client history select HISTORY_ID | 选择已有非空历史；--state-dir 私有状态根 |
| client doctor | --state-dir 私有状态根、--client-dir 已安装资产、--endpoint/--model 默认配置；--check-endpoint 显式联网；--limit 默认 20、范围 1..1000 |

管理结果为 JSON：退出 0 表示已处理，健康/成功看 issues/state；校验/启动错误 1，参数错误 2。任务失败并不使查询退出非零。local_ai_task 还接受 input/data、interactive、adapter/host/remote_project/image/submit_args，start 和 input 的 request_id 是稳定键。adopt 仅提供显式 CLI。SSH/Slurm/容器控制均需确认实际后端状态，见[限制](execution.md)。


## 从客户端查看推理压力

在 BCM 或其他能访问模型服务的客户端运行。默认使用已保存的 endpoint，读取 vLLM 的 `/metrics`。

```bash
./local-ai client metrics
./local-ai client metrics --interval 2 --count 5
```

终端默认显示英文，可用 `--lang zh` 切换为中文。

默认采一次。`--count` 为正整数，`--interval` 为正秒数（默认 2），首次立即采样，最后一次后退出。
用 `--endpoint http://GPU001:18000/v1` 临时指定实例。经过负载均衡时，请用单个后端的地址采样，以便比较同一个实例的计数器。

- 每行是一次快照。“排队中”是当时有几个请求等调度。“KV 缓存池使用率”是 vLLM 的缓存池占用；多引擎时显示最高值。
- 多次采样后会汇总排队次数和采样峰值。偶尔看到排队但队列很快清空，通常是短时并发。KV 使用率高，同时持续排队和出现新增抢占时，可检查 KV 缓存容量。
- 排队耗时和服务端首 token 耗时来自采样窗口内新增的请求观测。显示值是中位数所在直方图区间的边界；每项少于 5 个观测时显示“样本不足”。前缀缓存命中率按窗口内新增的前缀查询 token 计算。
- `—` 表示单项指标缺失。采样失败或计数器重置时，无法计算的窗口指标显示“不可用”。采样成功退出 0，任一次采样失败或配置无效退出 1，参数解析错误退出 2，Ctrl-C 退出 130。查询只读取指标。

## v2.0.1：恢复与兼容修正

以下新增包含于 v2.0.1，不在原 v2.0.0 归档中。

| 入口 | 行为 |
|---|---|
| client job recover JOB_ID | 仅已有 SSH/Slurm/容器任务；核验后端身份，控制器缺失时重启监控，不重新提交；支持原有 --state-dir |
| client job status JOB_ID | controller_running 表示本地控制器是否存活；terminal_confirmed_at 是已观察终态的时间，不表示当前网络健康 |
| client job output JOB_ID | 已确认终态可返回 source=cache；output_cache.complete、cached_output_complete 标明缓存覆盖范围；部分缓存不报告完整输出 |

local_ai_task 同样支持 recover，仍需原生控制权限；不解除暂停、不重置超时、不重放未知提交。backend_unverified 表示需排查连接/身份后重试。存活的控制器保留，并发恢复最多新建一个监控进程。终态输出异步收集，必要时再次 recover 补齐。

chat run 支持提示词前后放选项，如 chat run --format json "任务"；未知参数、多余位置提示词仍拒绝，-- 可分隔以减号开头的提示词。个人规则安装在修改结果中报告 legacy_copies_removed；只迁移管理区块和代码示例以外、能精确匹配所选模板的副本，并生成完整私有备份。

v2.1.3 提供 `document setup-pdf`：为当前用户准备可选 pypdf 文字后端，复用已有可用环境，默认在线 pip 安装到私有虚拟环境。`--wheel-dir DIR` 改用本机 wheel 目录并禁止包索引访问。结果 JSON 在 stdout，进度 stderr、日志在用户状态根 document-tools/install.log；失败退出 1。document doctor 增加 pdf_text_ready/pdf_render_ready/pdf_text_backend，读取不自动安装。用法及扫描件边界见[PDF 备用后端](documents.md#v213pdf-文字备用后端)。
