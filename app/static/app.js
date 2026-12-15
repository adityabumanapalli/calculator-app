// Calculator UI: builds the expression, sends it to the API and shows the history.

const expressionEl = document.getElementById("expression");
const resultEl = document.getElementById("result");
const historyList = document.getElementById("history-list");
const clearHistoryBtn = document.getElementById("clear-history");

let expression = "";
let justCalculated = false;

const OPERATORS = ["+", "−", "×", "÷"];

function render() {
  expressionEl.textContent = expression || "0";
}

function showMessage(text, isError = false) {
  resultEl.textContent = text;
  resultEl.classList.toggle("error", isError);
}

// The display uses friendly symbols; the API expects plain ones.
function toApiExpression(expr) {
  return expr.replaceAll("×", "*").replaceAll("÷", "/").replaceAll("−", "-");
}

function append(value) {
  // After "=", typing a number starts fresh; typing an operator continues from the result.
  if (justCalculated && !OPERATORS.includes(value)) {
    expression = "";
  }
  justCalculated = false;
  showMessage("");
  expression += value;
  render();
}

function backspace() {
  justCalculated = false;
  expression = expression.slice(0, -1);
  render();
}

function clearAll() {
  expression = "";
  justCalculated = false;
  showMessage("");
  render();
}

async function calculate() {
  if (!expression) return;
  try {
    const response = await fetch("/api/calculate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ expression: toApiExpression(expression) }),
    });
    const data = await response.json();
    if (!response.ok) {
      const detail = Array.isArray(data.detail) ? "Invalid input" : data.detail;
      showMessage(detail || "Something went wrong", true);
      return;
    }
    showMessage(`${expression} =`);
    expression = data.result;
    justCalculated = true;
    render();
    loadHistory();
  } catch {
    showMessage("Cannot reach the server", true);
  }
}

async function loadHistory() {
  try {
    const response = await fetch("/api/history?limit=50");
    const items = await response.json();
    historyList.innerHTML = "";
    if (items.length === 0) {
      const li = document.createElement("li");
      li.className = "empty";
      li.textContent = "No calculations yet";
      historyList.appendChild(li);
      return;
    }
    for (const item of items) {
      const li = document.createElement("li");
      const exprDiv = document.createElement("div");
      exprDiv.className = "h-expr";
      exprDiv.textContent = item.expression;
      const resultDiv = document.createElement("div");
      resultDiv.className = "h-result";
      resultDiv.textContent = item.result;
      li.append(exprDiv, resultDiv);
      li.addEventListener("click", () => {
        expression = item.result;
        justCalculated = true;
        showMessage("");
        render();
      });
      historyList.appendChild(li);
    }
  } catch {
    historyList.innerHTML = "";
  }
}

async function clearHistory() {
  await fetch("/api/history", { method: "DELETE" });
  loadHistory();
}

// Button clicks
document.querySelectorAll(".key").forEach((button) => {
  button.addEventListener("click", () => {
    const { value, action } = button.dataset;
    if (value) append(value);
    else if (action === "clear") clearAll();
    else if (action === "backspace") backspace();
    else if (action === "equals") calculate();
  });
});

clearHistoryBtn.addEventListener("click", clearHistory);

// Keyboard support
const KEY_MAP = { "*": "×", "/": "÷", "-": "−", "+": "+", "(": "(", ")": ")", ".": "." };

document.addEventListener("keydown", (event) => {
  if (/^[0-9]$/.test(event.key)) append(event.key);
  else if (KEY_MAP[event.key]) append(KEY_MAP[event.key]);
  else if (event.key === "Enter" || event.key === "=") {
    event.preventDefault();
    calculate();
  } else if (event.key === "Backspace") backspace();
  else if (event.key === "Escape") clearAll();
});

render();
loadHistory();
