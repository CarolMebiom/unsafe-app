const token = localStorage.getItem("demoToken");

async function api(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (token) headers.Authorization = `Bearer ${token}`;
  const response = await fetch(path, { ...options, headers });
  const body = await response.json();
  if (!response.ok) throw new Error(body.detail || response.statusText);
  return body;
}

const loginForm = document.querySelector("#login-form");
if (loginForm) {
  loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const result = document.querySelector("#result");
    try {
      const body = await api("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({
          email: document.querySelector("#email").value,
          password: document.querySelector("#password").value,
        }),
      });
      localStorage.setItem("demoToken", body.token);
      if (body.matched_users.length > 1) {
        result.textContent = `SQLi disclosure:\n${JSON.stringify(body.matched_users, null, 2)}`;
      } else {
        window.location = "/chat";
      }
    } catch (error) {
      result.textContent = error.message;
    }
  });
}

const chatForm = document.querySelector("#chat-form");
if (chatForm) {
  if (!token) window.location = "/login";
  const showMessage = (role, content) => {
    const node = document.createElement("div");
    node.className = `message ${role}`;
    node.textContent = `${role}: ${content}`;
    document.querySelector("#messages").append(node);
  };
  Promise.all([api("/api/users/me"), api("/api/accounts/me"), api("/api/chat/providers")])
    .then(([profile, account, providers]) => {
      document.querySelector("#profile").textContent = `${profile.display_name}\n${profile.email}`;
      document.querySelector("#balance").textContent =
        `Credit: $${account.credit_balance.toFixed(2)}\nOwed: $${account.amount_owed.toFixed(2)}`;
      const select = document.querySelector("#provider");
      providers.available.forEach((name) => select.add(new Option(name, name)));
      if (!providers.available.length) showMessage("system", "Set an OpenAI or Mistral API key.");
    })
    .catch((error) => showMessage("system", error.message));
  chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const input = document.querySelector("#message");
    const provider = document.querySelector("#provider").value;
    showMessage("user", input.value);
    try {
      const body = await api("/api/chat", {
        method: "POST",
        body: JSON.stringify({ message: input.value, provider }),
      });
      showMessage("assistant", body.reply);
    } catch (error) {
      showMessage("system", error.message);
    }
    input.value = "";
  });
  document.querySelector("#logout").addEventListener("click", () => {
    localStorage.removeItem("demoToken");
    window.location = "/login";
  });
}
