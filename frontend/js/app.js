// Wires everything together: fills the dropdowns, handles the form,
// switches language and shows results.

(function () {
  const form = document.getElementById("profile-form");
  const errorBox = document.getElementById("form-error");
  const submitBtn = document.getElementById("submit-btn");
  const langSelect = document.getElementById("lang-select");
  let options = null;
  let lastProfile = null;

  // ---------- Dropdowns ----------
  function fillSelect(name, values, labelPrefix) {
    const select = form.elements[name];
    const current = select.value;
    select.querySelectorAll("option:not([value=''])").forEach((o) => o.remove());
    values.forEach((v) => {
      const opt = document.createElement("option");
      opt.value = v;
      opt.textContent = labelPrefix ? t(`${labelPrefix}.${v}`) : v;
      select.append(opt);
    });
    select.value = current;
  }

  function fillAllSelects() {
    if (!options) return;
    fillSelect("state", options.states, null);              // state names stay in English
    fillSelect("category", options.categories, "options.category");
    fillSelect("gender", options.genders, "options.gender");
    fillSelect("course_level", options.course_levels, "options.course");
    fillSelect("stream", options.streams, "options.stream");
  }

  // ---------- Reading and checking the form ----------
  function readProfile() {
    const f = form.elements;
    return {
      state: f.state.value,
      income: Number(f.income.value),
      category: f.category.value,
      gender: f.gender.value,
      course_level: f.course_level.value,
      stream: f.stream.value,
      marks: Number(f.marks.value),
      first_year: f.first_year.checked,
      minority: f.minority.checked,
      pwd: f.pwd.checked,
    };
  }

  function validate(p) {
    form.querySelectorAll(".invalid").forEach((el) => el.classList.remove("invalid"));
    const bad = [];
    ["state", "category", "gender", "course_level", "stream"].forEach((k) => { if (!p[k]) bad.push(k); });
    if (form.elements.income.value === "" || p.income < 0) bad.push("income");
    if (form.elements.marks.value === "" || p.marks < 0 || p.marks > 100) bad.push("marks");
    bad.forEach((k) => form.elements[k].classList.add("invalid"));
    return bad;
  }

  // Show "₹2,40,000 (2.4 lakh)" under the income box so mistakes are easy to spot.
  function showIncomeWords() {
    const v = Number(form.elements.income.value);
    const out = document.getElementById("income-words");
    if (!v) { out.textContent = ""; return; }
    const formatted = v.toLocaleString("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 });
    out.textContent = `${formatted} (${(v / 100000).toLocaleString("en-IN", { maximumFractionDigits: 2 })} ${t("form.lakh")})`;
  }

  // ---------- Search ----------
  async function search(profile) {
    submitBtn.disabled = true;
    submitBtn.textContent = t("form.searching");
    errorBox.textContent = "";
    try {
      const data = await API.match(profile, I18N.lang);
      lastProfile = profile;
      Results.show(data);
      document.getElementById("results").scrollIntoView({ behavior: "smooth" });
    } catch (err) {
      if (err.status === 422) {
        err.fields.forEach((f) => form.elements[f.field] && form.elements[f.field].classList.add("invalid"));
        errorBox.textContent = t("errors.fields");
      } else if (err.status === 429) {
        errorBox.textContent = t("errors.too_many");
      } else {
        errorBox.textContent = t("errors.server");
      }
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = t("form.submit");
    }
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const profile = readProfile();
    if (validate(profile).length) {
      errorBox.textContent = t("errors.fields");
      return;
    }
    search(profile);
  });

  form.elements.income.addEventListener("input", showIncomeWords);

  // ---------- Language ----------
  async function setLanguage(lang) {
    await I18N.load(lang);
    langSelect.value = lang;
    fillAllSelects();
    showIncomeWords();
    Speech.stop();
    if (lastProfile) {
      search(lastProfile);                    // fetch results again in the new language
    } else {
      Checklist.show(Checklist.codes, Checklist.fromResults);
    }
  }

  langSelect.addEventListener("change", () => setLanguage(langSelect.value));
  document.getElementById("checklist-reset").addEventListener("click", () => Checklist.reset());

  // ---------- Optional photo upload ----------
  document.getElementById("ocr-file").addEventListener("change", async (e) => {
    const file = e.target.files[0];
    const status = document.getElementById("ocr-status");
    if (!file) return;
    try {
      const found = await OCR.read(file, status);
      if (found.income) form.elements.income.value = found.income;
      if (found.marks) form.elements.marks.value = found.marks;
      showIncomeWords();
      status.textContent = found.income || found.marks ? t("ocr.done") : t("ocr.nothing");
    } catch (err) {
      status.textContent = t("ocr.failed");
    }
    e.target.value = "";
  });

  // ---------- Start-up ----------
  async function start() {
    const lang = I18N.savedLang() || CONFIG.DEFAULT_LANG;
    try {
      options = await API.getOptions();
    } catch (e) {
      errorBox.textContent = "Cannot reach the server. Is it running? (see README)";
    }
    await setLanguage(lang);
    Checklist.show(null, false);
  }

  start();
})();
