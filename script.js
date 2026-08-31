document.querySelectorAll('.btn').forEach(btn => {
  btn.addEventListener('click', () => handleClick(btn));
});

async function handleClick(btn) {
  const endpoint = btn.dataset.endpoint;
  const mode = btn.dataset.mode;
  const input = document.getElementById(btn.dataset.target);
  const resultEl = document.getElementById(btn.dataset.result);
  const text = input.value.trim();

  if (!text) {
    showResult(resultEl, 'Please enter some text first.', true);
    return;
  }

  const originalLabel = btn.innerHTML;
  btn.disabled = true;
  btn.innerHTML = `<span class="btn-icon">⏳</span> Working…`;
  resultEl.classList.add('hidden');

  try {
    const res = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text }),
    });
    const data = await res.json();

    if (!res.ok) {
      showResult(resultEl, data.error || 'Something went wrong.', true);
    } else if (mode === 'sentiment') {
      const cls = data.label.toLowerCase();
      showResult(
        resultEl,
        `<span class="sentiment-badge ${cls}">${data.label}</span><br>Confidence: ${(data.score * 100).toFixed(1)}%`,
        false,
        true
      );
    } else if (mode === 'summarize') {
      showResult(resultEl, data.summary, false);
    } else if (mode === 'translate') {
      showResult(resultEl, data.translated, false);
    }
  } catch (e) {
    showResult(resultEl, 'Could not reach the server. Try again.', true);
  } finally {
    btn.disabled = false;
    btn.innerHTML = originalLabel;
  }
}

function showResult(el, content, isError, isHTML = false) {
  el.classList.remove('hidden', 'error');
  if (isError) el.classList.add('error');
  if (isHTML) {
    el.innerHTML = content;
  } else {
    el.textContent = content;
  }
}
