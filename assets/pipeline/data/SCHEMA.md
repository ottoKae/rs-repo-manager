# {{PROJECT_NAME}} 产品契约

状态：待根据实际产品填写，不代表已有数据或通过验收。

| 契约 | 实际定义 |
|---|---|
| 产品/发布/处理版本 | 待填写；记录父产品与处理签名 |
| 资产角色 | 原始来源、原生归档、派生、虚拟视图或缓存 |
| Catalog 与读取器 | 待填写类型、schema 版本、root_map 和 reader 版本 |
| 数组 | 形状、轴顺序、dtype、波段顺序 |
| 空间支持 | CRS、transform、shape、grid-id、分辨率组、像元中心/足迹 |
| 时间支持 | 实际采集 UTC、逐景/月度/年度语义、合成规则 |
| 数值语义 | raw DN/物理量、scale/offset、单位及有效范围 |
| 覆盖与质量 | nodata、有效覆盖、云/阴影/未知质量分别定义 |
| 质量配对 | 资产身份、观测时间、独立索引与允许的重采样 |
| 存储与血缘 | 权威数据根、状态根、父 manifest、生成配置与代码 |
| 恢复规则 | append/replace/resume/rebind 的实际支持范围 |
| 验收 | requested/completed/failed/missing 分母、区域与年份、回执 |

相同瓦片名或分辨率不代表同格网；目录或资产清单存在不代表像元有效。接入实际 reader/validator 后，在这里记录命令与最小真实读取证据。
