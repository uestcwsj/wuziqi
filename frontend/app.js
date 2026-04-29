const BOARD_SIZE = 15;
const boardEl = document.getElementById("board");
const statusEl = document.getElementById("status");
const difficultyEl = document.getElementById("difficulty");
const restartEl = document.getElementById("restart");

let board = [];
let gameOver = false;
let requestInProgress = false;

function emptyBoard() {
  return Array.from({ length: BOARD_SIZE }, () => Array.from({ length: BOARD_SIZE }, () => ""));
}

function renderBoard() {
  boardEl.innerHTML = "";
  for (let row = 0; row < BOARD_SIZE; row += 1) {
    for (let col = 0; col < BOARD_SIZE; col += 1) {
      const cell = document.createElement("button");
      cell.type = "button";
      cell.className = `cell ${board[row][col]}`;
      cell.dataset.row = String(row);
      cell.dataset.col = String(col);
      cell.disabled = gameOver || board[row][col] !== "";
      cell.addEventListener("click", onCellClick);
      boardEl.appendChild(cell);
    }
  }
}

async function startGame() {
  gameOver = false;
  requestInProgress = true;
  statusEl.textContent = "黑棋先手";
  try {
    const response = await fetch("/api/new-game", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ difficulty: difficultyEl.value }),
    });
    if (!response.ok) {
      board = emptyBoard();
      statusEl.textContent = "无法连接后端";
      renderBoard();
      return;
    }
    const data = await response.json();
    board = data.board;
    renderBoard();
  } catch (_err) {
    board = emptyBoard();
    statusEl.textContent = "无法连接后端";
    renderBoard();
  } finally {
    requestInProgress = false;
  }
}

async function onCellClick(event) {
  if (gameOver || requestInProgress) {
    return;
  }
  requestInProgress = true;
  const row = Number(event.currentTarget.dataset.row);
  const col = Number(event.currentTarget.dataset.col);
  try {
    const response = await fetch("/api/player-move", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ board, row, col, difficulty: difficultyEl.value }),
    });
    if (!response.ok) {
      const error = await response.json();
      statusEl.textContent = error.detail || "落子失败";
      return;
    }
    const data = await response.json();
    board = data.board;
    if (data.winner) {
      gameOver = true;
      statusEl.textContent = data.winner === "black" ? "你赢了" : "电脑赢了";
    } else if (data.is_draw) {
      gameOver = true;
      statusEl.textContent = "平局";
    } else {
      statusEl.textContent = "轮到你了";
    }
    renderBoard();
  } catch (_err) {
    statusEl.textContent = "网络错误，请重试";
  } finally {
    requestInProgress = false;
  }
}

restartEl.addEventListener("click", startGame);
startGame();
