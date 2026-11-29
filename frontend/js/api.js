// All calls to the backend live here, so the rest of the code never builds URLs itself.

window.API = {
  async getOptions() {
    const res = await fetch(`${CONFIG.API_BASE}/api/options`);
    if (!res.ok) throw new Error("options");
    return res.json();
  },

  // profile: {state, income, category, ...}; lang: "en" | "hi" | "mr"
  async match(profile, lang) {
    const res = await fetch(`${CONFIG.API_BASE}/api/match`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ profile, lang }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      const err = new Error(data.error || "request failed");
      err.fields = data.fields || [];
      err.status = res.status;
      throw err;
    }
    return data;
  },
};
