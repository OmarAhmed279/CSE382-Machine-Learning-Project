/*
      .-"""-.
     /  o o  \
    |    ^    |
     \  '-'  /
      '-----'
    made by sai :)
*/

const buttons = document.querySelectorAll(".nav-button");
const views = document.querySelectorAll(".view");

function showView(target) {
  buttons.forEach((item) => item.classList.toggle("active", item.dataset.view === target));
  views.forEach((view) => view.classList.toggle("active", view.id === target));
  window.scrollTo({ top: 0, behavior: "smooth" });
}

buttons.forEach((button) => {
  button.addEventListener("click", () => showView(button.dataset.view));
});

document.querySelectorAll("[data-view-link]").forEach((link) => {
  link.addEventListener("click", (event) => {
    event.preventDefault();
    showView(link.dataset.viewLink);
  });
});

document.addEventListener("keydown", (event) => {
  if (event.ctrlKey && event.shiftKey && event.key.toLowerCase() === "m") {
    event.preventDefault();
    showView("overview");
  }
});

if (window.report) {
  const { winner, rows, validation } = window.report;
  const byId = id => document.getElementById(id);
  const label = item => item.model.replaceAll("_", " ") + " / " + item.variant;
  byId("model-label").textContent = label(winner) + " · Selected by validation F1";
  byId("auc").textContent = winner.roc_auc.toFixed(4);
  byId("split").textContent = "Test set / " + rows.toLocaleString() + " bookings";
  const counts = winner.confusion_matrix.flat();
  document.querySelectorAll("#classification .matrix-grid strong").forEach((el, i) => {
    el.textContent = counts[i].toLocaleString();
  });
  for (const key of ["accuracy", "precision", "recall", "f1", "roc_auc"]) {
    const card = document.createElement("article");
    const metric = document.createElement("span");
    const value = document.createElement("strong");
    metric.textContent = key.toUpperCase().replace("_", "-");
    value.textContent = key === "roc_auc" ? winner[key].toFixed(3) : (100 * winner[key]).toFixed(1) + "%";
    if (key === "f1") card.classList.add("featured");
    card.append(metric, value);
    byId("scores").append(card);
  }
  validation.forEach(item => {
    const row = document.createElement("div");
    row.className = "locked-row";
    row.textContent = label(item) + "  " + item.f1.toFixed(4);
    byId("comparison").append(row);
  });
  if (location.hostname === "127.0.0.1") {
    const csv = byId("csv");
    csv.hidden = false;
    byId("csv-help").textContent = "Select sample_booking.csv or up to 100 bookings (100 KB total).";
    csv.onchange = async () => {
      if (!csv.files.length) return;
      const answer = byId("answer");
      answer.textContent = "Predicting…";
      try {
        const response = await fetch("/predict", { method: "POST", body: csv.files[0] });
        if (!response.ok) throw Error();
        const results = await response.json();
        answer.textContent = results.map((r,i) =>
          (i+1) + ". " + r.Prediction + " · " + (100*r.CancellationProbability).toFixed(2) + "% cancellation risk"
        ).join("\n");
      } catch {
        answer.textContent = "Check the file size, CSV columns and saved model.";
      }
    };
  }
}
