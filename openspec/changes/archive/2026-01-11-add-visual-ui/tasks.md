## 1. Implementation
- [x] 1.1 选型并引入 UI 框架依赖（Streamlit + mplfinance）
- [x] 1.2 新增 UI 应用入口（`quantify_stock.ui.app`），实现“参数面板 + 运行按钮 + 状态区”
- [x] 1.3 集成批量筛选：复用 screener 现有 API，展示结果表格（排序/过滤）
- [x] 1.4 实现单股复盘视图：使用 mplfinance 绘制 K 线 + 成交量 + 均线，并叠加信号标记
- [x] 1.5 实现导出：CSV/Parquet + 元数据（与 signal-screener spec 对齐）
- [x] 1.6 增加运行体验：进度提示、缓存命中提示与可读失败信息

## 2. Tests
- [x] 2.1 参数映射测试：UI 参数到后端调用参数的映射与默认值一致性
- [x] 2.2 导出元数据测试：导出内容包含必要复现信息且结构稳定
- [x] 2.3 最小 smoke：在小股票池与短区间下完成一次运行（优先使用本地缓存避免网络不稳定）

## 3. Docs / Examples
- [x] 3.1 README 增加 UI 启动与使用说明（含复现方式）
- [x] 3.2 增加一个最小 UI 使用示例（截图或演示步骤，可选）

