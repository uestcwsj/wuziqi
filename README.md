# 五子棋 (Gomoku)

人机对弈五子棋，支持简单、中等、困难三档电脑难度。

## 启动

```bash
uvicorn backend.app.main:app --reload
```

打开 http://127.0.0.1:8000

## 测试

```bash
# 全量非浏览器测试
pytest tests/backend tests/frontend -v

# 全量测试（含浏览器 E2E）
pytest -v

# 单个测试文件
pytest tests/backend/test_game_rules.py -v
```

## 玩法

- 玩家执黑先手，电脑执白后手
- 15x15 棋盘，连续五子即胜
- 横、竖、两条斜线均有效
