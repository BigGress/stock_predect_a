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
