const statusEl = document.getElementById("status");
const button = document.getElementById("test-button");

const setStatus = (message, kind) => {
  statusEl.textContent = message;
  statusEl.className = `status ${kind}`;
};

button.addEventListener("click", async () => {
  setStatus("正在测试...", "pending");
  button.disabled = true;

  try {
    const response = await fetch("/api/test", { method: "POST" });
    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(errorText || "请求失败");
    }
    const payload = await response.json();
    setStatus(`✅ ${payload.message} (生成 ${payload.generated} 张)`, "success");
  } catch (error) {
    setStatus(`❌ 测试失败: ${error.message}`, "error");
  } finally {
    button.disabled = false;
  }
});
