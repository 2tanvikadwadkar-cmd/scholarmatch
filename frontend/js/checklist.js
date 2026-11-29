// The document checklist. Before a search it shows common documents;
// after a search it shows exactly the documents the matched scholarships need.
// Ticks are saved in this browser only (localStorage), never on the server.

window.Checklist = {
  DEFAULT: ["income_certificate", "marksheet", "aadhaar", "bank_passbook", "caste_certificate", "photo"],
  codes: [],
  fromResults: false,

  loadTicks() {
    try { return JSON.parse(localStorage.getItem("sm-ticks") || "{}"); } catch (e) { return {}; }
  },

  saveTicks(ticks) {
    try { localStorage.setItem("sm-ticks", JSON.stringify(ticks)); } catch (e) { /* ignore */ }
  },

  show(codes, fromResults) {
    this.codes = codes && codes.length ? codes : this.DEFAULT;
    this.fromResults = Boolean(codes && codes.length && fromResults);
    this.render();
  },

  render() {
    const list = document.getElementById("checklist");
    const ticks = this.loadTicks();
    list.replaceChildren();

    this.codes.forEach((code) => {
      const li = document.createElement("li");
      const label = document.createElement("label");
      const box = document.createElement("input");
      box.type = "checkbox";
      box.checked = Boolean(ticks[code]);
      box.addEventListener("change", () => {
        const t2 = this.loadTicks();
        t2[code] = box.checked;
        this.saveTicks(t2);
        this.updateProgress();
      });
      const span = document.createElement("span");
      span.textContent = t(`docs.${code}`);
      label.append(box, span);
      li.append(label);
      list.append(li);
    });

    document.getElementById("checklist-intro").textContent =
      this.fromResults ? t("checklist.intro_results") : t("checklist.intro_default");
    this.updateProgress();
  },

  updateProgress() {
    const ticks = this.loadTicks();
    const done = this.codes.filter((c) => ticks[c]).length;
    const total = this.codes.length;
    const pct = total ? Math.round((done / total) * 100) : 0;
    document.getElementById("checklist-count").textContent = t("checklist.progress", { done, total });
    document.getElementById("checklist-percent").textContent = `${pct}%`;
    document.getElementById("checklist-bar").style.width = `${pct}%`;
  },

  reset() {
    this.saveTicks({});
    this.render();
  },
};
