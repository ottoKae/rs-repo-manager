# 仓库类型与证据适配（v1.1）

## 工具边界

`init_repository.py --profile algorithm|pipeline` 选择研究或数据管线模板，默认 algorithm 兼容原命令。研究模板也适用于回归、分割和变化检测；按任务填写指标与标签，不预设分类准确率。已有包结构不迁移套模板。

`audit_repository.py --profile auto|algorithm|pipeline --evidence-map <json>` 保留原目录/Git报告，增加 `evidence`。默认按仓库名及 marker 文件匹配内置适配；这是导航线索，仍应核对 README 与实际 checkout。显式 map 替代内置映射。

映射仅指向已有资料，不成为新的数据或实验真源。不执行记录的命令、不 import 项目模块、不联网、不自动访问远端；不会因一张历史回执就报告本轮通过。JSON 最多读 1 MiB，NPY/NPZ 只读数组头（最多32个数组），不验证数值、有效掩膜、哈希或科学结论。目录只确认存在，Parquet/Zarr 留给项目 reader。报告中 `complete` 仅指目录枚举，科学验收看证据项。

日常核对优先 `--evidence-only`，不递归盘点、不运行 Git 状态；报告明确 `inventory_state: not_requested`。需要体量和 Git 清单时省略该选项。大型旧库完整盘点可能耗时较长。

## 映射格式

~~~json
{
  "profile": "algorithm",
  "documents": [{"path": "data/SCHEMA.md", "role": "contract"}],
  "assets": [{"path": "D:/shared/release/features.npz", "role": "annual_native_features", "inspect": true}],
  "entries": [{"name": "replay", "command": "填写实际命令", "cwd": ".", "interpreter": "见 tests/README.md", "side_effects": "读取输入并写新回执", "evidence_paths": ["tests/README.md"]}],
  "validations": [{"path": "sampling/reports/acceptance.json", "inspect": true, "fields": ["shape", "years", "all_pixel_years_valid"]}]
}
~~~

相对路径以目标仓库为根，显式绝对路径允许访问共享文件；URI 只登记、不连接，Junction/符号链接只报告、不跟随。JSON字段支持点号选择（列表用数字索引），缺字段保留 `field_absent`。无适配、无 reader、不可访问与本机找不到分别报告，均不推断全局不存在。

内置映射只保留仓库相对路径和环境说明引用。需要检查外部数组时，在本机受忽略配置中填写 `assets`，通过 `--evidence-map` 使用，不把个人路径提交进技能包。报告会包含本机路径及选中的原始字段，应私有保存，不能直接当作脱敏发布文件。

状态说明：`file_present` 仅文件存在；`metadata_read` 读到声明字段/数组头；`historical_receipt_not_reexecuted` 为既有回执；入口统一 `registered_not_executed`。这些状态不等于本轮运行通过。

缺字段及入口证据文件的缺失也汇总到 `unresolved`。映射分组类型错误在加载入口给出字段提示；单个损坏数组头作为该项错误记录，继续检查其他资料。

## Agent 如何完成实际检查

1. 读 README/AGENTS/契约定位权威配置、解释器和入口，沿 CLI → 实际模块核对活动与冻结实现及跨库依赖。
2. 按本次任务选择既有 validator；记录 cwd、环境、最小输入、读写和联网行为。`doctor/dry-run` 不天然只读。
3. 需要实际验证时按用户任务授权调用已有工具，明确分母、数据版本及真实/合成输入；检查结构化 valid/errors/warnings，不只看退出码。输出写项目允许的新 run 目录。
4. 汇报本轮执行、历史证据、仅有代码和未覆盖内容。数据管线分别报告生产完成、本地交付、有效覆盖和消费端小窗验证；算法分别报告成员隔离、训练参考、共同评价队列、聚合与重载。

不另写通用投影、采样或训练算法，不用新台账替换已有 manifest/ledger。后续地图QA、归档恢复自动化和公开包检查独立按需扩展。
