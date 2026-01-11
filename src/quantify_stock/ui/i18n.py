ZH_CN = {
    "page.title": "Quantify Stock 界面",
    "app.title": "Quantify Stock - 信号筛选器",
    "sidebar.parameters": "参数",
    "sidebar.universe": "股票池",
    "sidebar.universe.type": "类型",
    "sidebar.universe.all": "全部 A 股",
    "sidebar.universe.custom": "自定义股票代码",
    "sidebar.universe.custom_symbols": "股票代码（逗号或空格分隔）",
    "sidebar.date_range": "日期区间",
    "sidebar.start_date": "开始日期",
    "sidebar.end_date": "结束日期",
    "sidebar.volume_signals": "成交量信号",
    "sidebar.high_volume_multiplier": "放量倍数阈值",
    "sidebar.double_volume_multiplier": "倍量倍数阈值",
    "sidebar.run": "运行筛选",
    "status.preparing": "正在准备执行...",
    "status.running": "正在运行筛选... 可能需要一些时间。",
    "error.execution_failed": "执行失败：{err}",
    "results.title": "筛选结果",
    "results.none": "未找到符合条件的结果。",
    "results.found": "共找到 {count} 条记录。",
    "results.download_csv": "下载 CSV",
    "results.repro_meta": "查看复现元数据",
    "detail.title": "个股复盘",
    "detail.select_symbol": "选择股票",
    "detail.no_data": "可视化区间内无数据。",
    "error.viz": "可视化错误：{err}",
    "welcome": "### 欢迎\n在左侧选择参数，然后点击 **运行筛选**。",
    "plot.date": "日期",
    "plot.double_vol": "倍量",
}


def t(key: str) -> str:
    return ZH_CN.get(key, key)

