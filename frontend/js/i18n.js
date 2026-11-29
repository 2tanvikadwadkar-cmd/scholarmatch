// Translations. Every element with data-i18n="some.key" gets its text from
// i18n/<lang>.json. Use t("some.key", {name: "value"}) in JavaScript.

window.I18N = {
  lang: "en",
  strings: {},

  async load(lang) {
    const res = await fetch(`i18n/${lang}.json`);
    if (!res.ok) throw new Error(`Missing translation file for ${lang}`);
    this.strings = await res.json();
    this.lang = lang;
    document.documentElement.lang = lang;
    try { localStorage.setItem("sm-lang", lang); } catch (e) { /* storage may be blocked */ }
    this.apply();
  },

  // Fill every data-i18n element on the page.
  apply() {
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const text = this.get(el.dataset.i18n);
      if (text) el.textContent = text;
    });
  },

  get(key) {
    return key.split(".").reduce((obj, part) => (obj ? obj[part] : undefined), this.strings);
  },

  savedLang() {
    try { return localStorage.getItem("sm-lang"); } catch (e) { return null; }
  },
};

// Short helper: t("results.count", {n: 3}) -> "You may be eligible for 3 scholarships"
window.t = function (key, params = {}) {
  let text = I18N.get(key);
  if (typeof text !== "string") return key;
  for (const [k, v] of Object.entries(params)) text = text.replaceAll(`{${k}}`, v);
  return text;
};
