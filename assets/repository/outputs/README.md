# 实验产物

~~~text
outputs/
├── runs/<run-id>/
│   ├── run_manifest.json
│   ├── resolved_config.json
│   ├── input_refs.json
│   ├── logs/
│   ├── predictions/
│   ├── metrics/
│   ├── figures/
│   ├── models/
│   └── REPORT.md
└── acceptance/<run-id>/      # 真实数据/模型验收
~~~

按实际产物创建子目录；零拟合实验不必创建 models。原型、参考轴、尺度和阈值也属于参考产物，需记录供体。

run-id 推荐 YYYYMMDDHHMM_topic_v1。manifest 记录运行状态、代码版本/实际参与文件哈希、数据版本、成员划分、年份、种子、评价协议及真实拟合次数。失败运行保留错误状态。

不复制原始 AEF/遥感数据。这里的产物不入 Git，备份位置和保留策略需单独登记；不因被忽略就自动删除。
