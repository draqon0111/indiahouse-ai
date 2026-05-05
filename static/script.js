function getValue(id) {
  return document.getElementById(id).value;
}

async function predictPrice() {
  const resultBox = document.getElementById("result");
  const btn = document.getElementById("predictBtn");

  const payload = {
    living_area: getValue("living_area"),
    lot_area: getValue("lot_area"),
    bedrooms: getValue("bedrooms"),
    bathrooms: getValue("bathrooms"),
    floors: getValue("floors"),
    built_year: getValue("built_year"),
    postal_code: getValue("postal_code"),
    condition: getValue("condition"),
    grade: getValue("grade"),
    schools: getValue("schools"),
    airport_distance: getValue("airport_distance"),
    waterfront: getValue("waterfront"),
    views: 0
  };

  btn.innerText = "Predicting...";
  btn.disabled = true;
  resultBox.classList.remove("hidden");
  resultBox.innerHTML = "<p>AI is calculating price...</p>";

  try {
    const response = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    const data = await response.json();

    if (!data.success) {
      resultBox.innerHTML = `<p>❌ ${data.error}</p>`;
      return;
    }

    resultBox.innerHTML = `
      <p class="tag">Prediction Result</p>
      <h2>Estimated House Price</h2>
      <div class="price">${data.price_text}</div>
      <div class="result-grid">
        <div class="result-box">
          <small>Expected Range</small>
          <strong>${data.range_text}</strong>
        </div>
        <div class="result-box">
          <small>Price per sqft</small>
          <strong>₹${data.per_sqft}</strong>
        </div>
        <div class="result-box">
          <small>AI Advice</small>
          <strong>${data.advice}</strong>
        </div>
      </div>
    `;
  } catch (error) {
    resultBox.innerHTML = `<p>❌ Server error: ${error.message}</p>`;
  } finally {
    btn.innerText = "Predict House Price";
    btn.disabled = false;
  }
}
