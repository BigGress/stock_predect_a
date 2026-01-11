# quantify-stock

面向 A 股的量化分析项目（数据获取、清洗、研究与回测）。

## 环境准备

本项目使用 uv 管理依赖与虚拟环境。

```bash
uv sync
```

开发依赖（测试、格式化、Notebook 支持）：

```bash
uv sync --group dev
```

## 常用命令

运行测试：

```bash
uv run pytest
```

启动 Jupyter 内核（在 VS Code 里选择该解释器即可）：

```bash
uv run python -m ipykernel --version
```

## Volume Analysis Screener

This project includes a volume pattern screener for A-shares.

### Features
- Data fetching via AkShare (cached locally as Parquet)
- Volume pattern detection:
  - Shrink Volume (缩量柱)
  - Ladder Volume (梯量柱)
  - High Volume (高量柱)
  - Low Volume (低量柱)
  - Double Volume (倍量柱)
  - Flat Volume (平量柱)
- Context analysis: Trend, Position, Breakout

### Usage

```python
from quantify_stock.screener.run import run_screener

# Run for all A-shares (fetches universe automatically)
# df = run_screener(start_date="20230101", end_date="20230131", output_path="results.csv")

# Run for specific symbols
df = run_screener(
    symbols=["000001", "600519"],
    start_date="20231001",
    end_date="20231031",
    output_path="results.csv"
)
```

See `examples/minimal_screener.py` for a complete example.

## Visual UI

Start the interactive web interface for screening and analysis:

```bash
uv run streamlit run src/quantify_stock/ui/app.py
```

Features:
- **Interactive Configuration**: Set date range and volume parameters via sidebar.
- **Batch Screening**: Run screener on All A-Shares or custom list.
- **Result Inspection**: View results in a table, sort/filter, and export to CSV with metadata.
- **Detailed Visualization**: Select a symbol to view candlestick charts overlaid with signals.

