# 五子棋 (Gomoku)

人机对弈五子棋，支持简单、中等、困难三档电脑难度。棋子落在棋盘横竖线交点。

## 环境要求

Python 3.8+（推荐 3.11+），Node.js（可选，用于 JS 语法检查）。

## 启动

```bash
pip install -e ".[test]"
uvicorn backend.app.main:app --reload
```

打开 http://127.0.0.1:8000

## 测试

```bash
# 默认测试（排除浏览器 E2E）
pytest -v

# 后端测试
pytest tests/backend -v

# 前端测试
pytest tests/frontend -v

# E2E 浏览器测试（需先安装 Playwright 浏览器）
pytest -m e2e tests/e2e -v
```

## AI 难度

| 难度 | 行为 |
|------|------|
| 简单 | 在已有棋子附近候选点中随机落子；能立即取胜时必下 |
| 中等 | 基于棋型评分选择最佳落点，优先获胜和阻挡 |
| 困难 | 在中等基础上使用 negamax 搜索（深度 2），评估多步攻防 |

## 玩法

- 玩家执黑先手，电脑执白后手
- 15x15 棋盘，棋子落在横竖线交点
- 连续五子即胜（横、竖、两条斜线均有效）
