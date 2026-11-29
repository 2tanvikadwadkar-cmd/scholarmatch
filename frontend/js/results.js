// Draws the result cards. Text from the server is always set with textContent
// (never innerHTML), so nothing in the data can inject code into the page.

window.Results = {
  lastResponse: null,

  el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = text;
    return node;
  },

  portalName(url) {
    try {
      const host = new URL(url).hostname;
      if (host.includes("scholarships.gov.in")) return t("portals.nsp");
      if (host.includes("mahadbt")) return t("portals.mahadbt");
      return host.replace(/^www\./, "");
    } catch (e) { return url; }
  },

  formatDate(iso) {
    const locale = { en: "en-IN", hi: "hi-IN", mr: "mr-IN" }[I18N.lang] || "en-IN";
    return new Date(iso + "T00:00:00").toLocaleDateString(locale, { day: "numeric", month: "short", year: "numeric" });
  },

  card(s, isNearMiss) {
    const c = this.el("article", "scheme");

    const head = this.el("div", "scheme-head");
    head.append(
      this.el("span", "badge", t(`provider.${s.provider_type}`)),
      this.el("span", `badge status-${s.status}`, t(`status.${s.status}`)),
    );
    c.append(head);

    c.append(this.el("h3", null, s.name));
    c.append(this.el("p", "muted small", s.provider_name));
    c.append(this.el("p", null, s.summary));
    c.append(this.el("p", "amount", s.amount));

    const deadlineText = s.deadline ? t("results.deadline", { date: this.formatDate(s.deadline) }) : t("results.deadline_unknown");
    c.append(this.el("p", "small", deadlineText));

    // Why you match / why you don't
    const reasons = this.el("ul");
    if (isNearMiss && s.failed_reason) reasons.append(this.el("li", "failed", s.failed_reason));
    s.reasons.forEach((r) => reasons.append(this.el("li", "reason", r)));
    if (s.reasons.length || s.failed_reason) {
      c.append(this.el("strong", "small", isNearMiss ? t("results.why_almost") : t("results.why")));
      c.append(reasons);
    }

    if (s.notes) c.append(this.el("p", "notes", `${t("results.also_check")} ${s.notes}`));

    // Documents
    c.append(this.el("strong", "small", t("results.documents")));
    const chips = this.el("div", "doc-chips");
    s.documents.forEach((d) => chips.append(this.el("span", "chip", t(`docs.${d}`))));
    c.append(chips);

    // Next steps (only for real matches)
    if (!isNearMiss) {
      c.append(this.el("strong", "small", t("results.next_steps")));
      const steps = this.el("ol", "steps");
      steps.append(
        this.el("li", null, t("steps.one")),
        this.el("li", null, t("steps.two", { portal: this.portalName(s.apply_url) })),
        this.el("li", null, t("steps.three")),
      );
      c.append(steps);
    }

    // Buttons
    const actions = this.el("div", "actions");
    const apply = this.el("a", "btn btn-primary btn-small", t("results.apply"));
    apply.href = s.apply_url;
    apply.target = "_blank";
    apply.rel = "noopener noreferrer";
    actions.append(apply);

    if (Speech.supported) {
      const listen = this.el("button", "btn btn-outline btn-small", `🔊 ${t("results.listen")}`);
      listen.type = "button";
      listen.addEventListener("click", () => {
        const spoken = [s.name, s.amount, ...s.reasons].join(". ");
        if (!Speech.speak(spoken, I18N.lang)) alert(t("speech.no_voice"));
      });
      actions.append(listen);
    }

    const source = this.el("a", "source", t("results.source", { date: this.formatDate(s.last_verified) }));
    source.href = s.source_url;
    source.target = "_blank";
    source.rel = "noopener noreferrer";
    actions.append(source);
    c.append(actions);

    return c;
  },

  show(data) {
    this.lastResponse = data;
    const list = document.getElementById("results-list");
    const summary = document.getElementById("results-summary");
    list.replaceChildren();

    summary.textContent = data.count === 0 ? t("results.none") : t("results.count", { n: data.count });
    document.getElementById("results-disclaimer").hidden = false;
    data.matches.forEach((s) => list.append(this.card(s, false)));

    const box = document.getElementById("near-miss-box");
    const nmList = document.getElementById("near-miss-list");
    nmList.replaceChildren();
    if (data.near_misses.length) {
      box.hidden = false;
      document.getElementById("near-miss-title").textContent = t("results.near_miss_title", { n: data.near_misses.length });
      data.near_misses.forEach((s) => nmList.append(this.card(s, true)));
    } else {
      box.hidden = true;
    }

    Checklist.show(data.checklist, true);
  },
};
