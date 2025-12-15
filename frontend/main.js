const chatWindow = document.getElementById("chat-window");
const inputEl = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const clearBtn = document.getElementById("clear-btn");
const resetBtn = document.getElementById("reset-btn");
const statusIntent = document.getElementById("status-intent");
const statusWaiting = document.getElementById("status-waiting");
const statusSession = document.getElementById("status-session");
const intentChips = document.getElementById("intent-chips");

let sessionId = localStorage.getItem("dsl_session_id");

function appendMessage(role, text) {
  const bubble = document.createElement("div");
  bubble.className = `bubble ${role}`;
  bubble.innerHTML = text.replace(/\n/g, "<br>");
  chatWindow.appendChild(bubble);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

function setStatus(intent, waiting, session) {
  statusIntent.textContent = intent || "尚未识别";
  statusWaiting.textContent = waiting ? "是" : "否";
  statusSession.textContent = session || "-";
}

async function sendMessage(customText) {
  const text = (customText ?? inputEl.value).trim();
  if (!text) return;
  appendMessage("user", text);
  inputEl.value = "";

  try {
    sendBtn.disabled = true;
    sendBtn.textContent = "发送中...";
    const resp = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, session_id: sessionId }),
    });
    const data = await resp.json();

    sessionId = data.session_id;
    localStorage.setItem("dsl_session_id", sessionId);
    (data.messages || []).forEach((m) => appendMessage("assistant", m));
    setStatus(data.intent, data.waiting_for_input, sessionId);
  } catch (err) {
    appendMessage("assistant", "请求失败，请检查服务是否已启动。");
    console.error(err);
  } finally {
    sendBtn.disabled = false;
    sendBtn.textContent = "发送";
  }
}

async function resetSession() {
  if (sessionId) {
    await fetch("/api/session/reset", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId }),
    }).catch(() => {});
  }
  sessionId = null;
  localStorage.removeItem("dsl_session_id");
  chatWindow.innerHTML = "";
  appendMessage(
    "assistant",
    "新的会话已开始。告诉我您的需求，例如“查询订单 12345”或“我要退款”。"
  );
  setStatus(null, false, null);
}

function wireEvents() {
  sendBtn.addEventListener("click", () => sendMessage());
  clearBtn.addEventListener("click", () => {
    chatWindow.innerHTML = "";
  });
  resetBtn.addEventListener("click", resetSession);

  inputEl.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
      e.preventDefault();
      sendMessage();
    }
  });

  document.querySelectorAll(".quick-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const prompt = btn.dataset.prompt;
      sendMessage(prompt);
    });
  });
}

async function loadIntents() {
  try {
    const resp = await fetch("/api/intents");
    const data = await resp.json();
    const fragment = document.createDocumentFragment();
    (data.intents || []).forEach((intent) => {
      const chip = document.createElement("span");
      chip.className = "chip";
      chip.textContent = intent;
      fragment.appendChild(chip);
    });
    intentChips.innerHTML = "";
    intentChips.appendChild(fragment);
  } catch (err) {
    intentChips.innerHTML = '<span class="chip">意图列表获取失败</span>';
    console.error(err);
  }
}

function init() {
  wireEvents();
  loadIntents();
  if (sessionId) {
    statusSession.textContent = sessionId;
  }
}

init();
