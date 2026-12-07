---
name: rs-repo-manager
description: 为遥感数据管线与算法研究新建或整理仓库，盘点数据契约、实际入口及验证证据，管理采样、实验、文档和归档。适用于仓库生命周期管理；不因普通算法修改自动重构整个项目。
---

# 遥感科研仓库管理

让下一位研究者或 Agent 能找到真实入口、理解数据与标签、复现指定实验。目录结构服务已有工作，不以目录整齐代替科研进展。

用户使用说明：[中文](README.md) / [English](README_EN.md)。先用简单语言说明用途和操作，再按需提供命令；不要让用户先理解内部文件布局才能使用。

## 按请求选工作模式

| 请求 | 执行内容 | 阅读/工具 |
|---|---|---|
| 新建仓库 | 确定目标、名称、数据根；生成最小骨架并填写真实契约 | [建库模板](assets/repository/README.md)、[命名和 README](references/naming-and-readme.md)、scripts/init_repository.py |
| 盘点或撰写整理计划 | 检查入口、Git 边界、代码依赖、数据和产物；输出可执行计划 | scripts/audit_repository.py、[已有仓库与归档](references/existing-and-archive.md) |
| 执行整理 | 按已有授权完成导航、配置、文档与必要的小规模迁移，重放相关结果 | 已有仓库与归档参考；不重新初始化非空目录 |
| 归档或每周整理 | 区分科研证据与缓存，登记运行状态，解决本次最影响复现的具体问题 | 已有仓库与归档参考；[用户手册](README.md)的自查表 |

只加载当前模式需要的参考。涉及数据形态、标签时间与评价口径时，读 [遥感数据契约](references/remote-sensing-contracts.md)。

v1.1：新建时区分 algorithm（分类/回归/变化检测等研究）与 pipeline（生产/读取/派生管线）；既有项目保留实际包名。盘点数据与入口时读 [证据适配](references/evidence-adapters.md)，复用已有 Catalog、配置和 validator，不建立第二份真源。[内置适配](references/project-adapters.json)覆盖 S1/S2/AEF/Resolver 和 AEF_emb2ts_map，仅用于导航。

## 执行边界

- 先读目标仓库及父级 AGENTS、README、数据契约、相关配置。适用用户规则优先；授权不重复询问。
- 请求“计划”时交付计划；请求执行时完成已授权的具体工作，不停在另写计划。
- 已有包名、封板源码、历史入口及他库引用先识别再变更。不能为套 core/ 模板打断已有 imports。
- 原始数据和已发布数据集只读；新派生数据使用新版本及父版本引用。遵守工作区共享数据存储规则，不另起特征库，不自动下载。
- 同一 source/site/stand 的角色、标签适用时间与原生空间支持保持可追溯。有效年度特征不等于该年度标签已确认。
- 输入在加载入口检查一次；内部复用已确认契约。不把所有遥感张量硬设为 N×T×64，不以地块均值替代像元，除非任务本身要求。
- 归档默认登记和保留。删除、覆盖原始数据、重写 Git 历史、推送或公开仓库不由“整理”一词自动授权。
- 专利或数据已经进入 Git 历史时，新增 .gitignore 不能清除历史。仅在实际发布任务中处理发布范围，不把日常整理变成反复审批。
- 版本控制覆盖代码、配置、契约和小型 fixture；大特征、模型和实验产物另存。ignored 不等于已备份或可删除。
- 生成文件改源头再生成；带字节哈希的冻结代码先核查 Git 换行规则，不全库格式化。
- 通用模板和内置适配不写个人目录、账号、服务器地址或凭据。本机路径从项目配置读取；盘点输出可能包含绝对路径、数据位置和原始回执字段，按本地私有报告保存，对外分享前脱敏。

## 可运行工具

以下命令中的 skill-root 是本 Skill 目录，repo-root 是目标项目，两者不可混淆。Windows 使用 py -3 -X utf8，避免捕获输出时中文路径乱码；其他平台使用 python3。

~~~text
py -3 -X utf8 <skill-root>/scripts/init_repository.py <new-repo> --name srf-dynamics --objective "基于多年遥感表征识别短轮伐人工林" --dry-run
py -3 -X utf8 <skill-root>/scripts/init_repository.py <new-repo> --name srf-dynamics --objective "基于多年遥感表征识别短轮伐人工林"
py -3 -X utf8 <skill-root>/scripts/audit_repository.py <repo-root>
py -3 -X utf8 <skill-root>/scripts/audit_repository.py <repo-root> --evidence-only
py -3 -X utf8 <skill-root>/scripts/init_repository.py <new-pipeline> --name native-cube --objective "原生格网数据生产与读取" --profile pipeline --dry-run
py -3 -X utf8 <skill-root>/scripts/audit_repository.py <repo-root> --profile pipeline --evidence-map <existing-artifact-pointers.json>
~~~

建库脚本只面向不存在或空目录；默认不初始化 Git，显式 --git-init 只创建本地版本库。模板没有训练或评价实现，不得声称已经能训练。

盘点脚本只读目标；--output 显式指定报告位置时才写报告，不覆盖已有文件。除目录/Git外按适配读取已有 JSON 字段、NPY/NPZ 数组头并关联入口、契约与历史回执；不读取像元值、不执行登记命令、不跟随链接、不自动迁移。`complete` 仅表示目录枚举完成；证据状态和缺项单列，不据文件存在宣称验收通过。

实际任务应沿入口核对解释器、cwd、活动/冻结模块及跨库引用，分别记录本轮验证、历史回执、仅有实现、未覆盖。时间标签区分时点状态、事件区间与持续经营；空间评价区分编码器、参考估计和分类头的数据暴露范围，按既有协议检查实际共同成员，不默认所有未标注评价域暴露都属于泄漏。

## 交付

交代实际改变、可点击路径、验证结果和仍待实现的入口。已有仓库以原路径兼容与可重放为验收依据；新仓库以骨架和契约清楚为完成，不虚构准确率或测试通过数。

新计划、日志使用项目规定的时间命名；无规定时采用 YYYYMMDDHHMM_简要任务或结果.md，并记录时区。真实实验使用独立 run-id，合成测试输出单独存放。

本 Skill 不依赖 Ponytail。用户明确要求 Ponytail 时可调用已安装插件处理具体代码整洁性，仍由本 Skill 维护数据、标签、实验与归档边界；不复制插件或强制装另一套工具。
