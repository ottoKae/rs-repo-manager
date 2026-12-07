# {{PROJECT_NAME}}

中文 | [English](README_EN.md)

目标：{{OBJECTIVE}}

初始化时间：{{CREATED_AT}}。当前为数据管线骨架，读取、生产和验收入口尚未实现。

## 当前状态

| 项目 | 当前记录 |
|---|---|
| 产品、区域、时间范围 | 待填写；区分观测时间和处理版本 |
| 原始来源、原生归档、派生产品 | 待填写权威存放位置、Catalog 类型、父版本 |
| 当前配置、运行与交付 | 待填写 plan/run-id、状态根、实际交付根和回执 |
| 实现与真实验收 | 尚未实现；目录存在不等于数据已交付 |
| 下一步及依赖 | 填写一个具体动作 |

## 环境与入口

记录解释器/环境文件、工作目录、实际 CLI 及配置。尚未接入的命令保留“未实现”，不生成假命令。

| 操作 | 实际入口及最小输入 | 副作用与验证证据 |
|---|---|---|
| 读取已有产品 | 未实现 | 待填写 |
| 有界生产与恢复 | 未实现 | 待注明写入/联网、append/replace/resume 规则 |
| 结构与交付验证 | 未实现 | 待填写 requested/completed/failed/missing 分母 |
| 下游小窗读取 | 未实现 | 待填写真实样例与消费端版本 |

`doctor`、`dry-run`、`validate` 的副作用须以实现为准。

## 导航

- [data/SCHEMA.md](data/SCHEMA.md)：格网、单位、掩膜、产品身份和读取契约。
- [src/README.md](src/README.md)：按实际包名实现生产与读取模块。
- [configs/](configs/)：参数与路径模板，已有状态不因改配置而自动兼容。
- [tests/README.md](tests/README.md)：公共测试、生产者样例、消费端集成。
- [docs/README.md](docs/README.md)：计划、契约、记录和归档。
- [outputs/README.md](outputs/README.md)：运行与验收产物；共享数据留在规定数据根。

Git 跟踪代码、配置、契约及小型 fixture；大产品另存并记录恢复入口。本骨架未配置 Git 远端或公开许可。
