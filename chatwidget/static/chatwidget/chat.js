document.addEventListener("DOMContentLoaded", () => {
  const root = document.getElementById("hocet-chat");
  if (!root) return;

  const panel = document.getElementById("hocet-chat-panel");
  const toggle = document.getElementById("hocet-chat-toggle");
  const bubble = document.getElementById("hocet-chat-bubble");
  const closeButton = document.getElementById("hocet-chat-close");
  const form = document.getElementById("hocet-chat-form");
  const input = document.getElementById("hocet-chat-input");
  const messages = document.getElementById("hocet-chat-messages");
  const sendButton = document.getElementById("hocet-chat-send");
  const endpoint = root.dataset.endpoint;
  const errorMessage = root.dataset.error || "Sorry, the chat is unavailable.";
  const retryLabel = root.dataset.retry || "Retry";
  const contactUrl = root.dataset.contactUrl || "/contact/";
  const contactLabel = root.dataset.contactLabel || "Contact us";
  const typingDelay = Number(root.dataset.typingDelay) || 1200;

  let typingBubble = null;
  let lastMessage = "";
  let conversationHistory = [];
  let userTimezone = "Africa/Dar_es_Salaam";
  try {
    userTimezone =
      Intl.DateTimeFormat().resolvedOptions().timeZone || userTimezone;
  } catch (error) {
    userTimezone = "Africa/Dar_es_Salaam";
  }
  try {
    const stored = JSON.parse(window.sessionStorage.getItem("hocetChatHistory") || "[]");
    if (Array.isArray(stored)) conversationHistory = stored;
  } catch (error) {
    conversationHistory = [];
  }

  const saveHistory = () => {
    try {
      window.sessionStorage.setItem(
        "hocetChatHistory",
        JSON.stringify(conversationHistory.slice(-8))
      );
    } catch (error) {
      /* storage can be disabled or full */
    }
  };

  const setOpen = (open) => {
    root.dataset.open = String(open);
    panel.classList.toggle("hidden", !open);
    panel.setAttribute("aria-hidden", String(!open));
    toggle.setAttribute("aria-expanded", String(open));
    bubble.classList.toggle("hidden", open);
    if (open) input.focus();
  };

  const scrollToLatest = () => {
    messages.scrollTop = messages.scrollHeight;
  };

  const appendMessage = (text, role) => {
    const bubble = document.createElement("div");
    bubble.className =
      role === "user"
        ? "ml-auto max-w-[85%] rounded-2xl rounded-tr-sm bg-hocet px-3.5 py-2.5 text-xs leading-relaxed text-white shadow-sm"
        : "max-w-[85%] rounded-2xl rounded-tl-sm bg-white px-3.5 py-2.5 text-xs leading-relaxed text-ink shadow-sm ring-1 ring-slate-100";
    bubble.textContent = text;
    messages.appendChild(bubble);
    scrollToLatest();
  };

  const appendTyping = () => {
    const bubble = document.createElement("div");
    bubble.className =
      "flex max-w-[85%] items-center gap-2 rounded-2xl rounded-tl-sm bg-white px-3.5 py-2.5 text-hocet shadow-sm ring-1 ring-slate-100";
    bubble.setAttribute("aria-label", "Loading");
    bubble.innerHTML =
      '<span class="flex items-center gap-1" aria-hidden="true">' +
      '<span class="h-1.5 w-1.5 animate-bounce rounded-full bg-hocet"></span>' +
      '<span class="h-1.5 w-1.5 animate-bounce rounded-full bg-hocet [animation-delay:150ms]"></span>' +
      '<span class="h-1.5 w-1.5 animate-bounce rounded-full bg-hocet [animation-delay:300ms]"></span>' +
      "</span>" +
      '<span class="text-[11px] font-semibold text-slate-500">HOCET AI</span>';
    messages.appendChild(bubble);
    typingBubble = bubble;
    scrollToLatest();
  };

  const removeTyping = () => {
    if (typingBubble) {
      typingBubble.remove();
      typingBubble = null;
    }
  };

  const waitForTyping = async (startedAt) => {
    const remaining = typingDelay - (Date.now() - startedAt);
    if (remaining > 0) {
      await new Promise((resolve) => setTimeout(resolve, remaining));
    }
  };

  const appendError = (message, onRetry, details = {}) => {
    const bubble = document.createElement("div");
    bubble.className =
      "max-w-[90%] rounded-2xl rounded-tl-sm bg-red-50 p-3 text-xs leading-relaxed text-red-700 ring-1 ring-red-100";
    bubble.setAttribute("role", "alert");

    const text = document.createElement("p");
    text.textContent = message || errorMessage;

    const actions = document.createElement("div");
    actions.className = "mt-2 flex flex-wrap items-center gap-3";

    const retry = document.createElement("button");
    retry.type = "button";
    retry.textContent = details.retryLabel || retryLabel;
    retry.className =
      "inline-flex h-8 items-center justify-center rounded-full bg-red-600 px-4 text-[11px] font-bold text-white transition-colors hover:bg-red-700 focus:outline-none focus-visible:ring-2 focus-visible:ring-red-500 focus-visible:ring-offset-2";
    retry.addEventListener("click", () => {
      bubble.remove();
      onRetry();
    });

    const contact = document.createElement("a");
    contact.href = details.contactUrl || contactUrl;
    contact.textContent = details.contactLabel || contactLabel;
    contact.className =
      "text-[11px] font-bold text-red-700 underline underline-offset-2 transition-colors hover:text-red-900 focus:outline-none focus-visible:ring-2 focus-visible:ring-red-500 focus-visible:ring-offset-2";

    actions.append(retry, contact);
    bubble.append(text, actions);
    messages.appendChild(bubble);
    scrollToLatest();
  };

  const setBusy = (busy) => {
    sendButton.disabled = busy;
    input.disabled = busy;
    sendButton.classList.toggle("opacity-60", busy);
  };

  const sendMessage = async (message, repeat = false) => {
    if (!message || sendButton.disabled) return;

    lastMessage = message;
    if (!repeat) {
      appendMessage(message, "user");
      conversationHistory.push({ role: "user", content: message });
      conversationHistory = conversationHistory.slice(-8);
      saveHistory();
    }
    input.value = "";
    setBusy(true);
    appendTyping();

    const startedAt = Date.now();
    let reply = null;
    let errorDetails = null;

    try {
      const response = await fetch(endpoint, {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message,
          history: conversationHistory.slice(-8),
          timezone: userTimezone,
        }),
      });
      const data = await response.json();
      if (!response.ok) {
        errorDetails = {
          message: data.error || errorMessage,
          retryLabel: data.retry_label || retryLabel,
          contactLabel: data.contact_label || contactLabel,
          contactUrl: data.contact_url || contactUrl,
        };
        throw new Error(errorDetails.message);
      }
      reply = data.reply || errorMessage;
      root.dataset.language = data.language || "";
    } catch (error) {
      errorDetails = errorDetails || { message: errorMessage };
    }

    await waitForTyping(startedAt);
    removeTyping();

    if (reply !== null) {
      appendMessage(reply, "bot");
      conversationHistory.push({ role: "assistant", content: reply });
      conversationHistory = conversationHistory.slice(-8);
      saveHistory();
    } else {
      appendError(
        errorDetails.message,
        () => sendMessage(lastMessage, true),
        errorDetails
      );
    }

    setBusy(false);
    input.focus();
  };

  toggle.addEventListener("click", () => setOpen(panel.classList.contains("hidden")));
  closeButton.addEventListener("click", () => setOpen(false));

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    sendMessage(input.value.trim());
  });
});
