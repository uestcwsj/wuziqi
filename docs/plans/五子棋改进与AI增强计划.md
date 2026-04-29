# 五子棋改进与 AI 增强 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 修复当前项目中发现的规则、测试、E2E 与前端棋盘落点问题，并显著增强简单、中等、困难三档电脑智能，让对弈更有乐趣。

**Architecture:** 保持当前 FastAPI + 原生 HTML/CSS/JS 架构，但把 AI 从单文件简单启发式拆成“棋型分析、候选点生成、评分、搜索策略”几个清晰模块。前端改为 15x15 交点坐标模型，棋子视觉中心与棋盘横竖线交点对齐；测试层补上 JS 语法检查、中文文案防乱码、交点布局和 AI 策略回归。

**Tech Stack:** Python 3.8+/3.11 决策、FastAPI、Pydantic、pytest、pytest markers、Node `--check`、原生 HTML/CSS/JavaScript、可选 Playwright E2E。

---

## 研究摘要

参考资料共同确认了几个设计方向：

- 五子棋棋子应落在横竖线交点，而不是方格中央。GomokuFive、Play Abstract Games、Gomoku.fun 都明确提到 stones/clicks on intersections。
- 标准对弈中中心控制、开放四、冲四、活三、双三、双四、多重威胁是核心策略点。
- AI 增强常见路线是：先生成已有棋子附近候选点，再进行棋型评分；中高难度使用 minimax / negamax + alpha-beta 剪枝；评分上通常让防守权重略高于进攻，避免只顾进攻漏掉对手胜点。
- 对当前项目而言，推荐渐进增强：简单档不再纯随机，中等档使用棋型评分，困难档使用有限深度搜索与剪枝，而不是一次性引入复杂 Renju 禁手或大型 AI 引擎。

参考链接：

- https://gomokufive.com/articles/gomoku-rules/
- https://gomokugame.org/
- https://playabstractgames.com/en/gomoku/rules
- https://gomoku.fun/how-to-play-gomoku
- https://dev.to/sendotltd/a-gomoku-ai-with-minimax-alpha-beta-pruning-and-pattern-based-evaluation-4lai
- https://blog.csdn.net/marble_xu/article/details/90647361

## 当前问题整理

1. `backend/app/game.py` 的 `is_draw()` 只判断棋盘是否满，没有排除已有胜者，可能出现既胜利又平局。
2. `tests/backend/test_game_rules.py` 的满盘平局数据有形成五连的风险，测试名和真实棋局不够严谨。
3. `pyproject.toml` 声明 Python `>=3.11`，但当前本机测试运行在 Python 3.8.6，环境约束不一致。
4. E2E 测试文案断言存在乱码，且 Playwright 在当前 Windows sandbox 中启动报 `PermissionError: [WinError 5]`，应标记为可选测试。
5. 前端静态测试只检查 DOM 字符串，不检查中文文案、JS 语法和真实 UI 状态。
6. 后端完全信任前端传入的 `board`，用户可伪造棋局状态；短期需增强合法性校验，中期可引入 `game_id` 服务端会话。
7. 三档 AI 难度都偏弱：简单档纯随机，中等档只能一手赢/挡，困难档没有真正搜索。
8. 棋子目前落在 CSS 方格中央，应改为落在线的交点。
9. 静态资源服务目前为每个文件手写路由，资源增长后维护成本较高。

## 推荐设计

### AI 难度重新定义

- 简单：保留一定随机性，但只在已有棋子附近候选点中随机；能立即获胜时必下胜点；对手有一手胜时以较高概率阻挡。目标是“新手能赢，但电脑不会明显乱下”。
- 中等：使用一层棋型评分，识别五连、活四、冲四、活三、眠三、活二；优先胜利，其次阻挡，再用攻防综合分选择候选点。目标是“能处理常见威胁，让玩家需要布局”。
- 困难：使用 negamax/minimax + alpha-beta 剪枝，搜索深度 2 到 3，候选点限制在已有棋子附近 2 格，按评分排序提高剪枝效率，并增加时间上限。目标是“能制造双威胁，并优先处理立即失败风险”。

### 棋盘交点布局

前端继续保留 15x15 逻辑坐标，但视觉上改成 14 个间隔构成的棋盘线网。每个 `.cell` 代表一个可点击交点，使用 CSS Grid 或绝对定位把按钮中心放在交点上；棋盘背景线使用 `linear-gradient` 或伪元素绘制，棋子圆心与交点严格对齐。

### 状态可信度

本轮不强制重写为服务端会话，避免范围过大；但增加 `validate_game_state()`，校验棋子数量、双方数量差、玩家回合前状态、已有胜者状态、棋盘合法值。下一轮可再把 API 改成 `game_id` 模式。

## 功能代码修改文件

- Modify: `backend/app/game.py`：修复平局逻辑，新增棋子数量/棋局状态校验函数。
- Modify: `backend/app/ai.py`：重构 AI 为候选点、棋型评分、简单/中等/困难策略。
- Create: `backend/app/patterns.py`：棋型识别、连续长度、开放端、棋型评分常量。
- Create: `backend/app/search.py`：困难档 negamax/minimax、alpha-beta、候选点排序与搜索限制。
- Modify: `backend/app/routes.py`：在玩家落子前校验棋局状态，处理伪造棋盘与已结束棋局。
- Modify: `backend/app/models.py`：必要时增加响应字段或错误模型，不改变现有核心 API 字段。
- Modify: `backend/app/main.py`：将静态文件服务改为 `StaticFiles`，保留 `/api/health`。
- Modify: `frontend/index.html`：修正中文文案，保持可访问语义。
- Modify: `frontend/styles.css`：重做棋盘线网和交点落子布局。
- Modify: `frontend/app.js`：修正中文文案，防止重复点击并保持交点坐标点击。
- Modify: `README.md`：修正中文文案，说明 Python 版本、普通测试、E2E 测试、AI 难度。
- Modify: `pyproject.toml`：统一 Python 版本策略，增加 pytest markers。

## 测试代码新增或修改文件

- Modify: `tests/backend/test_game_rules.py`
- Modify: `tests/backend/test_ai.py`
- Modify: `tests/backend/test_api.py`
- Create: `tests/backend/test_patterns.py`
- Create: `tests/backend/test_search.py`
- Modify: `tests/frontend/test_frontend_static.py`
- Create: `tests/frontend/test_frontend_quality.py`
- Modify: `tests/e2e/test_gomoku_flow.py`
- Modify: `tests/e2e/conftest.py`

## 功能点与测试点映射

| 功能点 | 正常路径测试 | 边界测试 | 异常测试 | 回归测试 | 可自动运行 |
| --- | --- | --- | --- | --- | --- |
| 平局逻辑修复 | `test_full_board_without_winner_is_draw` | `test_full_board_with_winner_is_not_draw` | `test_draw_rejects_invalid_board` | `test_existing_win_detection_still_works` | 是 |
| 棋局状态校验 | `test_valid_player_turn_state_passes` | `test_valid_counts_after_computer_move_passes` | `test_rejects_impossible_piece_counts` | `test_api_rejects_board_with_existing_winner` | 是 |
| 棋型识别 | `test_detect_open_four`、`test_detect_blocked_four` | `test_pattern_at_board_edge_is_blocked` | `test_pattern_rejects_invalid_piece` | `test_open_three_score_lower_than_open_four` | 是 |
| 简单 AI 增强 | `test_easy_ai_takes_immediate_win` | `test_easy_ai_uses_nearby_candidate_on_sparse_board` | `test_easy_ai_rejects_invalid_piece_pair` | `test_easy_ai_never_overwrites_stone` | 是 |
| 中等 AI 增强 | `test_medium_ai_blocks_open_four` | `test_medium_ai_prefers_center_when_board_empty` | `test_medium_ai_rejects_invalid_difficulty` | `test_medium_ai_prefers_open_four_over_open_three` | 是 |
| 困难 AI 搜索 | `test_hard_ai_finds_two_ply_forced_win` | `test_hard_ai_respects_time_limit_on_dense_board` | `test_search_rejects_full_board` | `test_hard_ai_blocks_immediate_loss_before_attack` | 是 |
| API 防伪造 | `test_player_move_accepts_valid_board` | `test_player_move_accepts_corner_move` | `test_player_move_rejects_impossible_board_counts` | `test_api_response_shape_stable` | 是 |
| 交点落子 | `test_board_has_intersection_layout_class` | `test_corner_intersections_are_clickable` | `test_clicking_occupied_intersection_does_not_change_board` | `test_stones_render_on_intersections_not_cells` | 静态测试是；视觉 E2E 有条件 |
| 中文与 JS 质量 | `test_frontend_contains_readable_chinese_labels` | `test_readme_mentions_e2e_optional` | `test_javascript_syntax_is_valid` | `test_no_mojibake_tokens_in_user_facing_files` | 是 |
| E2E 可选化 | `test_e2e_marked_with_e2e_marker` | `test_live_server_uses_free_port` | `test_e2e_skips_when_browser_unavailable` | `test_default_pytest_excludes_e2e` | 是，浏览器测试有条件 |

## 实施任务

### Task 1: 测试与环境基线加固

**Files:**
- Modify: `pyproject.toml`
- Modify: `README.md`
- Modify: `tests/e2e/test_gomoku_flow.py`
- Modify: `tests/e2e/conftest.py`
- Create: `tests/frontend/test_frontend_quality.py`

- [ ] **Step 1: 增加质量测试**

在 `tests/frontend/test_frontend_quality.py` 中新增测试，要求：

```python
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
USER_FACING_FILES = [
    ROOT / "README.md",
    ROOT / "frontend" / "index.html",
    ROOT / "frontend" / "app.js",
]


def test_javascript_syntax_is_valid():
    result = subprocess.run(
        ["node", "--check", str(ROOT / "frontend" / "app.js")],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr


def test_frontend_contains_readable_chinese_labels():
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    js = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")

    assert "五子棋" in html
    assert "简单" in html
    assert "中等" in html
    assert "困难" in html
    assert "轮到你了" in js
    assert "无法连接后端" in js


def test_no_mojibake_tokens_in_user_facing_files():
    suspicious = ["浜", "锛", "绠", "鍥", "杞", "骞", "鐢"]
    for path in USER_FACING_FILES:
        text = path.read_text(encoding="utf-8")
        assert not any(token in text for token in suspicious), path
```

- [ ] **Step 2: 标记 E2E 为可选**

在 `pyproject.toml` 中增加：

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
markers = [
  "e2e: browser-based end-to-end tests that require Playwright runtime"
]
addopts = "-m 'not e2e'"
```

在 `tests/e2e/test_gomoku_flow.py` 顶部增加：

```python
import pytest

pytestmark = pytest.mark.e2e
```

- [ ] **Step 3: 让 E2E 浏览器不可用时跳过**

在 `tests/e2e/conftest.py` 中捕获 Playwright 启动失败的说明，保留 `live_server_url`，并在 README 写明：

```bash
pytest -v
pytest -m e2e tests/e2e -v
```

- [ ] **Step 4: 运行自动测试**

Run: `pytest tests/frontend/test_frontend_quality.py tests/backend tests/frontend -v`

Expected: 新质量测试先暴露乱码或配置问题，修复后 PASS。

### Task 2: 修正规则层平局与棋局状态校验

**Files:**
- Modify: `backend/app/game.py`
- Modify: `tests/backend/test_game_rules.py`

- [ ] **Step 1: 添加失败测试**

在 `tests/backend/test_game_rules.py` 增加：

```python
from backend.app.game import validate_player_turn_state


def make_full_board_without_five():
    board = create_board()
    pattern = ["black", "black", "white", "white", "black", "white"]
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            board[row][col] = pattern[(row * 2 + col * 3) % len(pattern)]
    return board


def test_full_board_with_winner_is_not_draw():
    board = make_full_board_without_five()
    for col in range(5):
        board[0][col] = "black"

    assert check_winner(board) == "black"
    assert is_draw(board) is False


def test_full_board_without_winner_is_draw():
    board = make_full_board_without_five()

    assert check_winner(board) is None
    assert is_draw(board) is True


def test_valid_player_turn_state_passes():
    board = create_board()
    board = place_stone(board, 7, 7, "black")
    board = place_stone(board, 7, 8, "white")

    validate_player_turn_state(board)


def test_rejects_impossible_piece_counts():
    board = create_board()
    board[0][0] = "white"
    board[0][1] = "white"

    with pytest.raises(ValueError, match="invalid piece counts"):
        validate_player_turn_state(board)
```

- [ ] **Step 2: 实现规则修复**

在 `backend/app/game.py` 中：

- 将 `is_draw(board)` 改为先 `validate_board(board)`，再返回 `check_winner(board) is None and all(...)`。
- 新增 `count_pieces(board)`。
- 新增 `validate_player_turn_state(board)`，要求黑子数量等于白子数量，或黑子比白子多 1；已有胜者时拒绝继续落子。

- [ ] **Step 3: 运行规则测试**

Run: `pytest tests/backend/test_game_rules.py -v`

Expected: PASS。

### Task 3: 棋型识别与评分模块

**Files:**
- Create: `backend/app/patterns.py`
- Create: `tests/backend/test_patterns.py`

- [ ] **Step 1: 添加棋型测试**

`tests/backend/test_patterns.py` 应覆盖：

```python
from backend.app.game import create_board, place_stone
from backend.app.patterns import Pattern, classify_move, score_move


def test_detect_open_four():
    board = create_board()
    for col in range(4, 7):
        board = place_stone(board, 7, col, "white")

    assert classify_move(board, 7, 7, "white").best_pattern == Pattern.OPEN_FOUR


def test_detect_blocked_four_at_edge():
    board = create_board()
    for col in range(0, 3):
        board = place_stone(board, 0, col, "black")

    assert classify_move(board, 0, 3, "black").best_pattern == Pattern.BLOCKED_FOUR


def test_open_three_score_lower_than_open_four():
    board = create_board()
    board = place_stone(board, 7, 7, "white")
    board = place_stone(board, 7, 8, "white")

    open_three_score = score_move(board, 7, 9, "white")
    open_four_score = score_move(place_stone(board, 7, 9, "white"), 7, 10, "white")

    assert open_three_score < open_four_score


def test_pattern_rejects_invalid_piece():
    board = create_board()

    with pytest.raises(ValueError, match="invalid piece"):
        classify_move(board, 7, 7, "red")
```

- [ ] **Step 2: 实现棋型枚举与评分**

`backend/app/patterns.py` 设计：

- `Pattern` 枚举：`FIVE`、`OPEN_FOUR`、`BLOCKED_FOUR`、`OPEN_THREE`、`BLOCKED_THREE`、`OPEN_TWO`、`OTHER`。
- `PatternResult(best_pattern, open_ends, max_run, score)`。
- `classify_move(board, row, col, piece)`：临时把棋子放入空位，扫描 4 个方向，计算连续数量和开放端。
- `score_move(board, row, col, piece)`：返回评分，例如 `FIVE=1_000_000`、`OPEN_FOUR=100_000`、`BLOCKED_FOUR=20_000`、`OPEN_THREE=5_000`、`BLOCKED_THREE=500`、`OPEN_TWO=100`。

- [ ] **Step 3: 运行棋型测试**

Run: `pytest tests/backend/test_patterns.py -v`

Expected: PASS。

### Task 4: AI 候选点与三档难度增强

**Files:**
- Modify: `backend/app/ai.py`
- Modify: `tests/backend/test_ai.py`

- [ ] **Step 1: 添加 AI 行为测试**

在 `tests/backend/test_ai.py` 中新增或调整：

```python
def test_easy_ai_takes_immediate_win():
    board = create_board()
    for col in range(4):
        board = place_stone(board, 7, col, "white")

    move = choose_move(board, "easy", computer_piece="white", player_piece="black")

    assert (move.row, move.col) == (7, 4)


def test_easy_ai_uses_nearby_candidate_on_sparse_board():
    board = place_stone(create_board(), 0, 0, "black")

    move = choose_move(board, "easy", computer_piece="white", player_piece="black")

    assert abs(move.row - 0) <= 2
    assert abs(move.col - 0) <= 2


def test_easy_ai_rejects_invalid_piece_pair():
    with pytest.raises(ValueError, match="invalid piece pair"):
        choose_move(create_board(), "easy", computer_piece="white", player_piece="white")


def test_medium_ai_prefers_open_four_over_open_three():
    board = create_board()
    board = place_stone(board, 7, 7, "white")
    board = place_stone(board, 7, 8, "white")
    board = place_stone(board, 9, 9, "black")

    move = choose_move(board, "medium", computer_piece="white", player_piece="black")

    assert (move.row, move.col) in {(7, 6), (7, 9)}
```

- [ ] **Step 2: 重构候选点生成**

在 `backend/app/ai.py` 中新增：

- `validate_piece_pair(computer_piece, player_piece)`。
- `candidate_moves(board, radius=2)`：棋盘空时返回中心点；非空时只返回已有棋子周围 2 格内空位。
- 所有难度都只从候选点中选择，降低随机乱下。

- [ ] **Step 3: 实现简单与中等策略**

- 简单：立即胜利必下；对手立即胜利时阻挡；否则在候选点随机。
- 中等：立即胜利、立即阻挡、按 `score_move(computer) * 1.0 + score_move(player) * 1.15` 选最高分；同分时靠近中心优先。

- [ ] **Step 4: 运行 AI 测试**

Run: `pytest tests/backend/test_ai.py tests/backend/test_patterns.py -v`

Expected: PASS。

### Task 5: 困难 AI 搜索增强

**Files:**
- Create: `backend/app/search.py`
- Create: `tests/backend/test_search.py`
- Modify: `backend/app/ai.py`

- [ ] **Step 1: 添加搜索测试**

`tests/backend/test_search.py` 应包含：

```python
from backend.app.ai import choose_move
from backend.app.game import BOARD_SIZE, create_board, place_stone
from backend.app.search import search_best_move


def test_hard_ai_finds_two_ply_forced_win():
    board = create_board()
    board = place_stone(board, 7, 7, "white")
    board = place_stone(board, 7, 8, "white")
    board = place_stone(board, 8, 7, "white")
    board = place_stone(board, 6, 6, "black")

    move = choose_move(board, "hard", computer_piece="white", player_piece="black")

    assert (move.row, move.col) in {(7, 6), (7, 9), (8, 8), (6, 7)}


def test_hard_ai_respects_time_limit_on_dense_board():
    board = create_board()
    for row in range(5):
        for col in range(5):
            if (row + col) % 3 == 0:
                board = place_stone(board, row, col, "black" if (row + col) % 2 == 0 else "white")

    move = search_best_move(board, computer_piece="white", player_piece="black", depth=2, time_limit_ms=300)

    assert 0 <= move.row < BOARD_SIZE
    assert 0 <= move.col < BOARD_SIZE


def test_search_rejects_full_board():
    board = [["black" for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]

    with pytest.raises(ValueError, match="board is full"):
        search_best_move(board, computer_piece="white", player_piece="black")
```

- [ ] **Step 2: 实现搜索模块**

`backend/app/search.py` 设计：

- `evaluate_board(board, computer_piece, player_piece)`：扫描候选点，计算电脑潜力分减玩家潜力分，玩家分乘以 `1.15`。
- `ordered_candidates(board, computer_piece, player_piece)`：按当前一步评分排序。
- `search_best_move(board, computer_piece, player_piece, depth=2, time_limit_ms=800)`。
- `negamax(board, depth, alpha, beta, current_piece, other_piece, started_at, time_limit_ms)`。

- [ ] **Step 3: 接入困难难度**

在 `choose_move(..., "hard", ...)` 中：

- 先检查一手胜和一手必挡。
- 再调用 `search_best_move(depth=2)`。
- 如果超时或无候选，回退到中等策略。

- [ ] **Step 4: 运行搜索与 AI 测试**

Run: `pytest tests/backend/test_search.py tests/backend/test_ai.py -v`

Expected: PASS。

### Task 6: API 防伪造与错误响应增强

**Files:**
- Modify: `backend/app/routes.py`
- Modify: `backend/app/models.py`
- Modify: `tests/backend/test_api.py`

- [ ] **Step 1: 添加 API 异常测试**

在 `tests/backend/test_api.py` 增加：

```python
def test_player_move_rejects_impossible_board_counts():
    board = create_board()
    board[0][0] = "white"
    board[0][1] = "white"

    response = client.post(
        "/api/player-move",
        json={"board": board, "row": 7, "col": 7, "difficulty": "medium"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "invalid piece counts"


def test_api_rejects_board_with_existing_winner():
    board = create_board()
    for col in range(5):
        board = place_stone(board, 0, col, "black")

    response = client.post(
        "/api/player-move",
        json={"board": board, "row": 7, "col": 7, "difficulty": "medium"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "game is already over"
```

- [ ] **Step 2: 在路由层调用状态校验**

在 `player_move()` 的 `place_stone()` 前调用 `validate_player_turn_state(request.board)`。保持现有响应字段不变，避免前端回归。

- [ ] **Step 3: 运行 API 测试**

Run: `pytest tests/backend/test_api.py -v`

Expected: PASS。

### Task 7: 前端交点落子与中文文案修复

**Files:**
- Modify: `frontend/index.html`
- Modify: `frontend/styles.css`
- Modify: `frontend/app.js`
- Modify: `tests/frontend/test_frontend_static.py`
- Modify: `tests/frontend/test_frontend_quality.py`

- [ ] **Step 1: 增加交点布局静态测试**

在 `tests/frontend/test_frontend_static.py` 增加：

```python
def test_board_has_intersection_layout_class():
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")

    assert "intersection-board" in html
    assert "--cell-gap" in css
    assert "transform: translate(-50%, -50%)" in css


def test_stones_render_on_intersections_not_cells():
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")

    assert ".cell.black::after" in css
    assert ".cell.white::after" in css
    assert "left: 50%" in css
    assert "top: 50%" in css
```

- [ ] **Step 2: 修改 HTML 类名与中文**

`frontend/index.html` 中棋盘区域改为：

```html
<section id="board" class="board intersection-board" aria-label="五子棋棋盘"></section>
```

确认 `title`、`h1`、难度、按钮、状态默认文本均为可读中文。

- [ ] **Step 3: 修改 CSS 为交点布局**

核心 CSS 设计：

```css
.board {
  --points: 15;
  --cell-gap: clamp(22px, 6vw, 46px);
  position: relative;
  display: grid;
  grid-template-columns: repeat(var(--points), var(--cell-gap));
  grid-template-rows: repeat(var(--points), var(--cell-gap));
  width: calc(var(--cell-gap) * (var(--points) - 1));
  height: calc(var(--cell-gap) * (var(--points) - 1));
  margin: calc(var(--cell-gap) / 2);
  background-color: #d6a85f;
  background-image:
    linear-gradient(to right, rgba(71, 45, 15, 0.65) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(71, 45, 15, 0.65) 1px, transparent 1px);
  background-size: var(--cell-gap) var(--cell-gap);
}

.cell {
  position: relative;
  width: var(--cell-gap);
  height: var(--cell-gap);
  transform: translate(-50%, -50%);
  border: 0;
  padding: 0;
  background: transparent;
}

.cell.black::after,
.cell.white::after {
  content: "";
  position: absolute;
  left: 50%;
  top: 50%;
  width: 72%;
  height: 72%;
  border-radius: 50%;
  transform: translate(-50%, -50%);
}
```

实现时需要实测第 0 行第 0 列、最后一行最后一列仍可点击，且棋子没有被裁切。若 CSS Grid 的负向平移造成边缘裁切，应给 `.board-shell` 或 `.app-shell` 增加足够 padding。

- [ ] **Step 4: 前端 JS 保持 15x15 坐标**

`frontend/app.js` 继续使用 `dataset.row`、`dataset.col`，但确保点击锁：

- 请求进行中时禁用棋盘或忽略重复点击。
- 错误时恢复可点击状态。
- 中文文案全部修正为真实 UTF-8。

- [ ] **Step 5: 运行前端测试**

Run: `pytest tests/frontend -v`

Expected: PASS。

### Task 8: 静态资源服务与 README 更新

**Files:**
- Modify: `backend/app/main.py`
- Modify: `README.md`
- Modify: `tests/frontend/test_frontend_static.py`

- [ ] **Step 1: 修改静态资源服务测试**

确保以下测试存在：

```python
def test_frontend_index_served_from_root():
    response = client.get("/")

    assert response.status_code == 200
    assert "五子棋" in response.text


def test_static_assets_are_served():
    assert client.get("/styles.css").status_code == 200
    assert client.get("/app.js").status_code == 200
```

- [ ] **Step 2: 使用 StaticFiles**

在 `backend/app/main.py` 中：

- 保留 `app.include_router(router)`。
- 保留 `/api/health`。
- 使用 `app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")`。
- 注意挂载顺序：API 路由和 health 先注册，静态文件最后挂载。

- [ ] **Step 3: README 更新**

README 需要说明：

- 推荐 Python 版本。
- 启动命令。
- 默认测试 `pytest -v` 不跑 E2E。
- E2E 命令 `pytest -m e2e tests/e2e -v`。
- 三档 AI 的行为差异。
- 棋子落在线的交点。

- [ ] **Step 4: 运行测试**

Run: `pytest tests/backend tests/frontend -v`

Expected: PASS。

### Task 9: 集成回归验证

**Files:**
- Modify: `tests/e2e/test_gomoku_flow.py`
- Modify: `tests/e2e/conftest.py`

- [ ] **Step 1: 修正 E2E 中文断言**

将乱码断言改为：

```python
assert re.search(r"轮到你了|你赢了|电脑赢了|平局", page.locator("#status").inner_text())
```

网络错误断言改为：

```python
assert "无法连接后端" in page.locator("#status").inner_text()
```

- [ ] **Step 2: 增加交点点击 E2E**

新增测试：

```python
def test_corner_intersections_are_clickable(page, live_server_url):
    page.goto(live_server_url)

    page.locator(".cell").first.click()

    assert page.locator(".cell.black").count() == 1
```

- [ ] **Step 3: 运行默认回归**

Run: `pytest -v`

Expected: 默认跳过 E2E，后端与前端质量测试 PASS。

- [ ] **Step 4: 有浏览器权限时运行 E2E**

Run: `pytest -m e2e tests/e2e -v`

Expected: 在 Playwright 可启动的环境中 PASS；在当前受限环境中应被明确跳过或给出 README 中记录的环境原因。

## 自动化测试策略

### 默认自动运行

- `pytest -v`
- `pytest tests/backend -v`
- `pytest tests/frontend -v`
- `pytest tests/backend/test_patterns.py tests/backend/test_search.py -v`
- `node --check frontend/app.js`

### 有条件自动运行

- `pytest -m e2e tests/e2e -v`
- 条件：Playwright 浏览器依赖已安装，且当前 Windows/CI 环境允许 Playwright 创建子进程和管道。

### 正常路径测试

- 合法棋局状态通过校验。
- 简单 AI 能下在候选点并抓住立即胜利。
- 中等 AI 能按棋型评分选择更强点。
- 困难 AI 能通过搜索找到二步威胁。
- 玩家点击交点后黑子出现，电脑响应白子。

### 边界测试

- 满盘无胜者为平局。
- 满盘有胜者不是平局。
- 棋盘边缘棋型的开放端识别正确。
- 角落交点可点击且棋子不被裁切。
- 困难 AI 在密集棋盘中遵守时间上限。

### 异常测试

- 非法棋子对被拒绝。
- 非法棋局数量被拒绝。
- 已经结束的棋局拒绝继续落子。
- 满盘搜索抛出清晰错误。
- 前端网络错误显示中文提示。
- JS 语法错误会使质量测试失败。

### 回归测试

- API 响应字段保持稳定。
- AI 不覆盖已有棋子。
- 困难 AI 仍优先阻挡对手立即胜利。
- 中文文案不再乱码。
- 默认测试不会因为 Playwright 权限问题失败。
- 交点布局不会退回方格中央落子。

## 回滚方案

建议实现前确认 Git 工作区干净：

```bash
git status --short
```

每个任务单独提交：

```bash
git add <changed-files>
git commit -m "feat: complete gomoku improvement task"
```

如果某个任务失败：

- 未提交：恢复该任务修改文件，删除该任务新增测试或模块。
- 已提交：执行 `git revert HEAD` 回退最近任务。
- 多任务已提交：逐个 `git revert <commit-sha>`，优先保留计划文档。

分模块回滚建议：

- AI 增强回滚：恢复 `backend/app/ai.py`，删除 `backend/app/patterns.py`、`backend/app/search.py`、`tests/backend/test_patterns.py`、`tests/backend/test_search.py`。
- 规则校验回滚：恢复 `backend/app/game.py` 和 `backend/app/routes.py` 中新增校验调用。
- 前端交点回滚：恢复 `frontend/styles.css`、`frontend/index.html`、`frontend/app.js`。
- E2E 可选化回滚：恢复 `pyproject.toml` markers/addopts 与 `tests/e2e/*`。
- 静态资源服务回滚：恢复 `backend/app/main.py` 的手写静态路由。

## 执行顺序建议

1. 先做 Task 1，保证测试环境和乱码检查可靠。
2. 做 Task 2，修复规则基础，避免 AI 和 API 建在错误语义上。
3. 做 Task 3，再做 Task 4，让 AI 评分有稳定底座。
4. 做 Task 5，给困难档加入搜索。
5. 做 Task 6，加固 API 防伪造。
6. 做 Task 7，修复交点落子与前端中文。
7. 做 Task 8 和 Task 9，收尾静态服务、README 与回归测试。

## 自检清单

- 每个功能点都有至少一个测试点。
- 已包含正常路径、边界、异常和回归测试。
- 已说明哪些测试可以自动运行，哪些需要浏览器条件。
- 已明确功能代码要修改或新增哪些文件。
- 已明确测试代码要新增或修改哪些文件。
- 已包含 AI 设计参考资料和改进路线。
- 已包含棋子落到交点的前端改造方案。
- 已包含回滚方案。
- 本计划只新增文档，不执行实现。
