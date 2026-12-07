# 命名与 README

## 名称分三层

| 层次 | 命名建议 |
|---|---|
| 管理工具/Skill | rs-repo-manager：不绑定某一年、某树种或某模型 |
| 研究项目 | 按科学任务命名，如 srf-dynamics、forest-type-mapping；已有名字保持兼容 |
| 数据/运行 | 数据使用稳定 release_id；运行使用时间＋简要主题＋版本 |

不要给长期项目起 final、new2、test-final 名字。已有项目不因不符合 kebab-case 就自动改名。

## README 是入口，不是全部历史

优先放目标与状态，然后放实际环境、数据契约、真实命令、方法与结果入口。读者应能从 README 找到一条“输入→计算→结果”的路径。

尚未接数据的新仓库可以没有可运行模型；明确标“未实现”，比编造 python benchmark/evaluate_all.py 更有用。先写命令后实现时，单列为计划命令，不能标“已验证”。

环境配置记录实际使用的工具与依赖，不强制从 conda 切成 uv。使用哪个数据版本、哪个 split、哪段年份应在命令或配置中明确。

历史决定移到 docs/logs 或 archive；根 README 只保留当前有效说明。重要结论链接原实验报告，不把历史测试通过数当成本轮结果。

## 文档与运行命名

- 新计划、日志、审查：YYYYMMDDHHMM_简要任务或结果.md，记时区。
- 稳定契约：README.md、AGENTS.md、data/SCHEMA.md。
- 运行：YYYYMMDDHHMM_topic_v1；重复运行另建 ID，不覆盖完成批次。
- 数据：沿用项目 release_id 和父版本关系，不能仅改文件名宣称新版本。
- 历史文件保留真实日期；同一分钟冲突增加主题后缀，不伪造时间。

## 目录职责而非固定拼写

core、src/<package> 或 forestry_embedding 都能承载可复用实现。sampling、benchmark、ablation 是职责边界，不要求已有仓库全部物理重排。

docs 分类可以按实际需要逐步建立；不要让同一协议在三个 README 中出现相互冲突的完整副本。小项目优先一个清晰入口和少量真实文件。
