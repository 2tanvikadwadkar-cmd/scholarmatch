// "Listen" button: reads a scholarship aloud using the browser's built-in voices.
// Free and offline. Hindi and Marathi need a matching voice on the device
// (Chrome on Android and Windows usually has Hindi; Marathi varies).

window.Speech = {
  supported: "speechSynthesis" in window,

  voiceFor(lang) {
    const wanted = { en: ["en-IN", "en-GB", "en-US", "en"], hi: ["hi-IN", "hi"], mr: ["mr-IN", "mr", "hi-IN"] }[lang];
    const voices = speechSynthesis.getVoices();
    for (const code of wanted) {
      const v = voices.find((voice) => voice.lang.replace("_", "-").toLowerCase().startsWith(code.toLowerCase()));
      if (v) return v;
    }
    return null;
  },

  // Returns false if no suitable voice exists, so the caller can show a message.
  speak(text, lang) {
    if (!this.supported) return false;
    speechSynthesis.cancel();
    const voice = this.voiceFor(lang);
    if (!voice && lang !== "en") return false;
    const u = new SpeechSynthesisUtterance(text);
    if (voice) { u.voice = voice; u.lang = voice.lang; }
    u.rate = 0.95;
    speechSynthesis.speak(u);
    return true;
  },

  stop() {
    if (this.supported) speechSynthesis.cancel();
  },
};

// Some browsers load the voice list a moment after the page.
if (Speech.supported) speechSynthesis.onvoiceschanged = () => speechSynthesis.getVoices();
