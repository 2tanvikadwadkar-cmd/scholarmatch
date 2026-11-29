// OPTIONAL: read income and marks from a photo of a certificate or marksheet.
// Uses Tesseract.js, which runs inside the browser: the photo never leaves the device.
// The library (about 2 MB) is downloaded only the first time someone uploads a photo,
// so this one feature needs internet. Reading takes 10-30 seconds on a phone.

window.OCR = {
  LIB_URL: "https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js",

  loadLibrary() {
    if (window.Tesseract) return Promise.resolve();
    return new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = this.LIB_URL;
      s.onload = resolve;
      s.onerror = () => reject(new Error("Could not load the OCR library. Are you online?"));
      document.head.append(s);
    });
  },

  // Turn "2,40,000" or "240000/-" into 240000
  toNumber(text) {
    return Number(text.replace(/[^\d.]/g, ""));
  },

  // Look for the income: a number of 5-8 digits on a line that mentions income.
  findIncome(text) {
    const lines = text.split("\n");
    const keywords = /(income|annual|उत्पन्न|आय|rs\.?|₹)/i;
    let best = null;
    for (const line of lines) {
      if (!keywords.test(line)) continue;
      for (const m of line.matchAll(/\d[\d,]{3,}(\.\d+)?/g)) {
        const n = this.toNumber(m[0]);
        if (n >= 10000 && n <= 10000000) best = best === null ? n : Math.max(best, n);
      }
    }
    return best;
  },

  // Look for a percentage such as "78.40 %" or "Percentage: 78.4"
  findMarks(text) {
    const pct = [...text.matchAll(/(\d{2}(?:\.\d{1,2})?)\s*%/g)].map((m) => Number(m[1]));
    const labelled = [...text.matchAll(/percent(?:age)?\D{0,10}(\d{2}(?:\.\d{1,2})?)/gi)].map((m) => Number(m[1]));
    const all = [...labelled, ...pct].filter((n) => n > 0 && n <= 100);
    return all.length ? all[0] : null;
  },

  async read(file, statusEl) {
    statusEl.textContent = t("ocr.loading");
    await this.loadLibrary();
    statusEl.textContent = t("ocr.reading");
    const result = await Tesseract.recognize(file, "eng");
    const text = result.data.text || "";
    return { income: this.findIncome(text), marks: this.findMarks(text) };
  },
};
