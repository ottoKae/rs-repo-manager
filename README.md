<p align="center">
  <img src="assets/logo.svg" width="224" height="189" alt="RS Repo Manager — project folder, data grid and connected repository nodes">
</p>

<p align="center">中文 · <a href="README_EN.md">English</a></p>

<p align="center">
  <strong>遥感项目，从建库到归档。</strong><br>
  让代码入口、数据契约与实验记录清楚可追溯。
</p>

<p align="center">
  <a href="SKILL.md"><img src="https://img.shields.io/badge/Agent-Skill-042566" alt="Coding-agent skill"></a>
  <a href="#三种常见任务"><img src="https://img.shields.io/badge/Profiles-Research%20%2B%20Pipeline-FE7402" alt="Research and data-pipeline templates"></a>
  <a href="#想自己运行工具"><img src="https://img.shields.io/badge/Tools-Python%20stdlib-3776AB" alt="Tools built with the Python standard library"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-042566" alt="Apache License 2.0"></a>
</p>

<p align="center"><a href="#最简单的用法直接告诉-agent">直接使用</a> &nbsp;·&nbsp; <a href="#怎样启用">怎样启用</a> &nbsp;·&nbsp; <a href="#想自己运行工具">命令行工具</a></p>

---

**RS Repo Manager 是面向 Codex 等 Coding Agent 的遥感科研仓库管理 Skill。** 用自然语言说明目标，它会结合项目现有记录，帮助你新建、检查或整理算法研究与数据管线仓库。

你可以让它新建一个研究项目，也可以让它检查、整理已有项目。它附带两个小工具：一个创建项目目录和说明文件，一个只读盘点已有仓库。具体迁移、文档整理和归档由 Agent 根据你的要求完成。

它不提供遥感分类模型，也不会因为“整理仓库”就自动下载数据、启动训练或推送 GitHub。

## 初始化后的目录结构

新建项目时，可选择 **算法研究（`algorithm`，默认）** 或 **数据管线（`pipeline`）**。下面展示初始化工具实际生成的骨架；子目录中的说明性 `README.md` 已省略。

**算法研究模板** · 适用于分类、回归、分割与变化检测，围绕数据、核心方法、采样、基准与消融组织工作。

```text
forest-study/
├── README.md                 # 项目目标、当前状态与运行入口
├── README_EN.md              # 英文项目说明
├── AGENTS.md                 # Agent 协作规则与操作边界
├── .gitattributes            # 文本换行与二进制文件规则
├── .gitignore                # 数据、产物与本机配置忽略规则
├── configs/
│   └── paths.example.json    # 数据与输出路径配置示例
├── data/
│   ├── SCHEMA.md             # 形状、单位、格网、标签与索引契约
│   ├── raw/                  # 原始数据位置说明；原件保持只读
│   └── processed/            # 派生数据与版本说明
├── core/                     # 可复用算法、数据读取与指标
├── sampling/                 # 采样、空间/时间划分与成员清单
├── benchmark/                # 主方法与基准共用的评价协议
├── ablation/                 # 单变量消融与配置说明
├── tests/                    # 测试源码与小型合成样例
├── docs/                     # 方法、计划、日志与归档入口
└── outputs/                  # 按 run-id 组织产物；产物不入 Git
```

初始化会创建目录、说明文件和路径配置示例。**模型、数据加载、采样与评价代码仍待实现**；`core/` 等目录初始仅含职责说明。共享数据保留在已有数据根，通过配置引用。

<details>
<summary><strong>数据管线模板 · 展开查看初始化结构</strong></summary>

选择 `--profile pipeline` 后，用 `src/` 承载生产与读取模块，保留配置、数据契约、测试和运行记录。

```text
native-cube/
├── README.md                 # 产品、当前状态与生产/读取入口
├── README_EN.md              # 英文项目说明
├── AGENTS.md                 # 数据、运行与交付规则
├── .gitattributes            # 文本换行与二进制文件规则
├── .gitignore                # 数据、产物与本机配置忽略规则
├── configs/
│   └── paths.example.json    # 数据与输出路径配置示例
├── data/
│   ├── SCHEMA.md             # 产品身份、格网、单位与读取契约
│   ├── raw/                  # 原始来源与归档位置说明
│   └── processed/            # 派生产品与父版本说明
├── src/                      # 按实际包名实现生产与读取模块
├── tests/                    # 结构验证与消费端集成测试
├── docs/                     # 计划、契约、记录与归档入口
└── outputs/                  # 运行和验收产物；产物不入 Git
```

管线模板初始也只有说明与配置，生产、读取和验收入口需后续实现。

</details>

查看[算法模板](assets/repository/README.md)、[管线模板](assets/pipeline/README.md)或[初始化命令](#想自己运行工具)。已有项目保留实际包名、数据位置和入口，按需要整理。

## 最简单的用法：直接告诉 Agent

将下面的“目标仓库路径”替换成你的项目位置，即可直接发送：

> 使用 $rs-repo-manager 检查“目标仓库路径”。告诉我项目做什么、数据和代码入口在哪里，以及最需要修正的三个问题。先检查，不改文件。

> 使用 $rs-repo-manager 整理“目标仓库路径”。明确 README、数据格式、运行入口和实验记录，保留原始数据、冻结结果和我未提交的改动。

> 使用 $rs-repo-manager 创建一个短轮伐人工林识别项目，先建立目录和输入输出说明，尚未实现的功能如实标明。

> 使用 $rs-repo-manager 归档指定实验，保留输入、代码、配置、结果和重放方法的关联。

你要提供的是**目标路径和本次想完成的事**。已有仓库记录过的环境、数据和命令，Agent 应先自己查。需要计划就说“只写计划”；需要执行就说“开始整理”。

## 怎样启用

本工作区从 `.agents/skills/rs-repo-manager/SKILL.md` 发现本技能，无需再向用户目录复制一份。如果新会话没有列出它，可以直接让 Agent 读取 [SKILL.md](SKILL.md)，或重新打开会话。

在其他工作区使用时，将完整技能包放到该客户端支持的技能发现目录，再按上述方式调用。仅复制 README 不会安装技能。

## 三种常见任务

| 你要做什么 | 它会怎么做 | 你会拿到什么 |
|---|---|---|
| 新建项目 | 选择算法研究或数据管线模板，先预览再创建 | README、AGENTS、数据格式说明、配置示例和目录骨架 |
| 检查已有项目 | 先读项目说明、配置和证据，必要时再查全部目录及 Git | 数据、代码入口、已有验证和缺项的清单 |
| 整理或归档 | Agent 查清依赖后，执行本次需要的调整并核对相关入口 | 清晰的文档和路径、可追溯的实验记录及实际验证结果 |

算法模板适用于分类、回归、分割和变化检测。管线模板适用于遥感数据生产、读取及派生。已有项目保持真实包名和结构，不强行套模板。

## 想自己运行工具

工具使用 Python 标准库；**建议 Python 3.11+**，可直接读取 TOML。更早版本不能读取 TOML 时会在报告中说明。Git 初始化和 Git 状态检查需要安装 Git。

以下 PowerShell 示例从工作区根目录运行，替换示例项目路径：

```powershell
$skillRoot = '.agents/skills/rs-repo-manager'

# 1. 快速检查已有项目：只查已登记的资料，不遍历所有历史产物
py -3 -X utf8 "$skillRoot/scripts/audit_repository.py" './methods/example-repository' --evidence-only

# 2. 需要统计目录体量及 Git 状态时，再运行完整盘点
py -3 -X utf8 "$skillRoot/scripts/audit_repository.py" './methods/example-repository'

# 3. 预览新建算法项目；确认内容后去掉 --dry-run 才实际创建
py -3 -X utf8 "$skillRoot/scripts/init_repository.py" './forest-study' --name forest-study --objective '识别短轮伐人工林' --profile algorithm --dry-run

# 数据管线项目将 --profile algorithm 换成 --profile pipeline
```

macOS/Linux 使用同一套脚本：

```bash
skill_root="/path/to/rs-repo-manager"
python3 "$skill_root/scripts/audit_repository.py" /path/to/project --evidence-only
python3 "$skill_root/scripts/init_repository.py" ./forest-study --name forest-study --objective "Identify short-rotation plantations" --profile algorithm --dry-run
```

建库只接受不存在或空目录。可额外指定 `--git-init` 建立本地 Git，不配置远端。模板中的模型和数据读取入口初始为“尚未实现”，不代表已经能训练。

## 怎么看检查结果

盘点默认输出 JSON。`--output` 可保存到一个新文件，父目录需已存在，不覆盖旧报告。

| 结果 | 说人话 |
|---|---|
| `metadata_read` | 读到了字段或数组形状，还没检查像元数值是否正确 |
| `unresolved` | 缺文件、缺字段、无法读取等需要处理的项目 |
| `registered_not_executed` | 找到了命令记录，但本轮没有执行 |
| `historical_receipt_not_reexecuted` | 找到了以前的验收记录，本轮没有重跑 |
| `no_adapter` | 没有该项目的资料映射，需要 Agent 先查 README，或提供映射 |

内置映射为 S1/S2/AEF-GRiTS、GRiTS-Resolver 和 AEF_emb2ts_map 提供导航。其他项目仍可完整盘点；如需自动关联指定资料，可用 `--evidence-map`，格式见[证据适配说明](references/evidence-adapters.md)。映射指向原文件，不替代原文件。

`--evidence-only` 不检查 Git。完整报告中的 `complete` 只表示目录枚举是否完整，不能当作数据或算法验收通过。

**报告可能包含本机路径和原始回执字段，请私有保存，对外分享前脱敏。** 通用模板不包含个人账号、服务器地址或凭据；本机映射可保存为受忽略的 `*.local.json`。

## 项目整理后应该清楚什么

- README：目标、当前状态、环境、最小真实命令和下一步。
- 数据契约：数组形状、轴顺序、单位、格网、掩膜、标签时间和成员索引。
- 代码：实际入口、复用模块，以及活动代码与冻结代码的关系。
- 实验：输入版本、划分、配置、预测、指标和重放入口。
- 文档：计划、方法、日志和历史归档各有入口。

详细布局见[算法模板](assets/repository/README.md)、[管线模板](assets/pipeline/README.md)。命名、README 写法及归档方式见[命名指南](references/naming-and-readme.md)和[旧库整理与归档](references/existing-and-archive.md)。

## 每周花十分钟检查

- README 的入口和当前数据版本还能找到吗？
- 新实验能对应到配置、划分、代码和结果吗？
- 一次性脚本是否归入所属诊断目录，而非散落根目录？
- 原始数据、临时测试和正式实验产物是否分清？
- Git 是否误收了大文件、个人信息或无关改动？
- 被忽略的实验结果是否有必要的备份及恢复入口？

优先解决最影响当前复现的一到三项，不要求每周重构或重跑模型。Ponytail 可按需帮助检查和精简实现，本技能不强制安装它或其他管理框架。

## 维护技能本身

`SKILL.md` 是 Agent 入口，`scripts/` 是工具，`assets/` 是建库模板，`references/` 是按需阅读的说明，`tests/` 验证真实工具行为。技能代码用本地 Git 追溯；测试临时数据和检查报告不进入版本库。

```powershell
$testRunId = Get-Date -Format 'yyyyMMddHHmmss'
py -3 -X utf8 .agents/skills/rs-repo-manager/tests/test_repository_tools.py --run-dir ".tmp/tests/rs-repo-manager/$testRunId" -v
```

测试目录须是新的独立目录。源码测试和真实数据验收分开保存；技能本身没有上传或远端发布功能。

## 许可证

本工具采用 [Apache License 2.0](LICENSE)。该许可证适用于本技能包，不自动改变所管理项目或数据的许可。
