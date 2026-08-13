/* Text-to-Speech & Accessibility Helper for Low-Literacy Mode */

function speakText(text, lang = 'en-US') {
  if ('speechSynthesis' in window) {
    window.speechSynthesis.cancel(); // Stop ongoing speech
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = lang;
    utterance.rate = 0.9;
    window.speechSynthesis.speak(utterance);
  } else {
    alert("Audio speech synthesis is not supported on this browser.");
  }
}

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.speak-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      const text = btn.getAttribute('data-speak-text') || btn.innerText;
      const lang = btn.getAttribute('data-lang') || 'en-US';
      speakText(text, lang);
    });
  });
});
