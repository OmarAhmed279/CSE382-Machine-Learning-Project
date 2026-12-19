/*
      .-"""-.
     /  o o  \
    |    ^    |
     \  '-'  /
      '-----'
     made by sai :)
*/

const SERVER_RUNNING = location.protocol === "http:" || location.protocol === "https:";

const FIELD_OPTIONS = {
  ArrivalDateMonth: [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
  ],
  Meal: ["BB", "HB", "FB", "SC"],
  MarketSegment: [
    "Online TA", "Offline TA/TO", "Direct", "Corporate", "Groups",
    "Complementary", "Aviation", "Undefined",
  ],
  DistributionChannel: ["TA/TO", "Direct", "Corporate", "GDS", "Undefined"],
  ReservedRoomType: ["A", "B", "C", "D", "E", "F", "G", "H", "L", "P"],
  DepositType: ["No Deposit", "Refundable", "Non Refund"],
  CustomerType: ["Transient", "Transient-Party", "Contract", "Group"],
};

const PROFILE_PERCENT_FIELDS = new Set([
  "share", "kids_share", "posthoc_cancel_rate",
]);

let DASHBOARD = null;
let TESTCASE_HISTORY = [];
let TESTCASE_CASE_ID = 1;

function byId(id) {
  return document.getElementById(id);
}

function setText(id, value) {
  const node = byId(id);
  if (node) node.textContent = value;
}

function h(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(props || {})) {
    if (value === null || value === undefined || value === false) continue;
    if (key === "class") node.className = value;
    else if (key === "text") node.textContent = value;
    else if (key === "for") node.htmlFor = value;
    else if (key === "disabled") node.disabled = Boolean(value);
    else if (key === "hidden") node.hidden = Boolean(value);
    else if (key.startsWith("on") && typeof value === "function") {
      node.addEventListener(key.slice(2).toLowerCase(), value);
    } else {
      node.setAttribute(key, value === true ? "" : String(value));
    }
  }
  appendChildren(node, children);
  return node;
}

function appendChildren(node, children) {
  for (const child of children.flat(Infinity)) {
    if (child === null || child === undefined || child === false) continue;
    node.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
}

function fmt(value, digits = 4) {
  return typeof value === "number" && Number.isFinite(value) ? value.toFixed(digits) : "—";
}

function fmtPct(value, digits = 1) {
  return typeof value === "number" && Number.isFinite(value)
    ? `${(100 * value).toFixed(digits)}%`
    : "—";
}

function fmtInt(value) {
  return typeof value === "number" && Number.isFinite(value)
    ? value.toLocaleString()
    : "—";
}

const TITLE_OVERRIDES = {
  xgboost: "XGBoost",
  kmeans: "K-Means",
  gmm: "GMM",
  pca: "PCA",
  lda: "LDA",
  r2: "R2",
};

function title(value) {
  const text = String(value ?? "");
  const override = TITLE_OVERRIDES[text.toLowerCase()];
  if (override) return override;
  return text
    .replaceAll("_", " ")
    .replace(/\b\w/g, (character) => character.toUpperCase());
}

function fieldLabel(name) {
  return String(name)
    .replace(/([a-z0-9])([A-Z])/g, "$1 $2")
    .replace(/\bAdr\b/g, "ADR")
    .replace(/\bId\b/g, "ID");
}

function formatParamValue(value) {
  if (value === null || value === undefined) return "null";
  if (typeof value === "number") {
    return Number.isInteger(value) ? String(value) : String(Number(value.toPrecision(5)));
  }
  if (typeof value === "object") return JSON.stringify(value);
  return String(value);
}

function formatParams(params) {
  if (!params || typeof params !== "object" || !Object.keys(params).length) return "—";
  return Object.entries(params)
    .map(([key, value]) => `${key.replace(/^model__/, "").replace(/^pca__/, "pca_")}: ${formatParamValue(value)}`)
    .join(", ");
}

function assetUrl(path) {
  if (!path) return "";
  const clean = String(path).replace(/^\/+/, "");
  return SERVER_RUNNING ? `/${clean}` : `../${clean}`;
}

function renderTable(container, columns, rows, options = {}) {
  if (!container) return;
  if (!rows || !rows.length) {
    container.replaceChildren(h("p", { class: "empty-state", text: options.empty || "No data available." }));
    return;
  }
  const header = h(
    "tr",
    {},
    columns.map((column) => h("th", { class: column.numeric ? "num" : "" }, column.label))
  );
  const body = h(
    "tbody",
    {},
    rows.map((row, index) => {
      const rowClass = options.rowClass ? options.rowClass(row, index) : "";
      return h(
        "tr",
        { class: rowClass },
        columns.map((column) => {
          const raw = column.value ? column.value(row, index) : row[column.key];
          const content = column.render
            ? column.render(row, index)
            : column.format
              ? column.format(raw, row, index)
              : (raw ?? "—");
          return h("td", { class: column.numeric ? "num" : "" }, content);
        })
      );
    })
  );
  container.replaceChildren(
    h("div", { class: "table-wrap" }, h("table", { class: "data-table" }, h("thead", {}, header), body))
  );
}

function renderCards(container, cards) {
  container.replaceChildren(
    ...cards.map((card) =>
      h(
        "article",
        { class: card.featured ? "featured" : "" },
        h("span", { text: card.label }),
        h("strong", { text: card.value }),
        h("small", { text: card.note || "" })
      )
    )
  );
}

function renderPlots(container, entries) {
  const valid = entries.filter((entry) => entry && entry.path);
  if (!valid.length) {
    container.replaceChildren(h("p", { class: "empty-state", text: "No plot images are available yet." }));
    return;
  }
  container.replaceChildren(
    ...valid.map((entry) =>
      h(
        "figure",
        { class: "plot-card" },
        h("span", { text: entry.title }),
        h("img", { src: assetUrl(entry.path), alt: entry.title, loading: "lazy" })
      )
    )
  );
}

function renderTuningCards(container, rows, renderExtra) {
  if (!rows.length) {
    container.replaceChildren(h("p", { class: "empty-state", text: "No tuned results saved yet." }));
    return;
  }
  container.replaceChildren(
    ...rows.map((row) => {
      const params = row.best_params ?? row.best_search?.params ?? null;
      const cvF1 =
        row.best_cv_f1 !== undefined
          ? row.best_cv_f1
          : row.cv_f1_mean !== undefined
            ? row.cv_f1_mean
            : undefined;
      const details = h(
        "dl",
        {},
        h("dt", { text: "CV folds" }), h("dd", { text: row.cv_folds ?? "—" }),
        h("dt", { text: "Search iterations" }), h("dd", { text: row.n_iter ?? "—" }),
        h("dt", { text: "Best CV score" }), h("dd", {
          text: cvF1 !== undefined
            ? fmt(cvF1, 4)
            : row.best_cv_neg_mse !== undefined
              ? `${fmt(row.best_cv_neg_mse, 4)} (neg MSE)`
              : row.silhouette !== undefined
                ? `Silhouette ${fmt(row.silhouette, 4)}`
                : "—",
        }),
        h("dt", { text: "Best params" }), h("dd", { text: formatParams(params) })
      );
      const card = h(
        "div",
        { class: "tuning-card" },
        h("h4", { text: `${title(row.model || row.algorithm)} / ${row.variant || "tuned"}` }),
        details
      );
      if (renderExtra) {
        const extra = renderExtra(row);
        if (extra) card.append(extra);
      }
      return card;
    })
  );
}

function bindNavigation() {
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
}

function renderOverview(data) {
  const summary = data.dataset?.summary || {};
  const audit = data.classification?.audit || {};
  const regressionLeader = data.regression?.leader;
  const selected = data.classification?.selected;
  const selectedTest = data.classification?.selected_test;
  const clusteringLeader = data.clustering?.leader;

  setText("overview-rows", fmtInt(summary.rows));
  setText("overview-cols", fmtInt(summary.columns));
  setText("overview-dupes", fmtInt(summary.duplicate_rows));
  setText("overview-cancel", fmtPct(summary.cancellation_rate));
  setText("overview-reg-r2", fmt(regressionLeader?.R2, 4));
  setText("overview-reg-model", regressionLeader ? `${title(regressionLeader.model)} / ${regressionLeader.variant}` : "—");
  setText("overview-cls-auc", fmt(selectedTest?.roc_auc, 4));
  setText("overview-cls-model", selectedTest ? `${title(selectedTest.model)} / ${selectedTest.variant}` : selected ? `${title(selected.model)} / ${selected.variant}` : "—");
  setText("overview-clu-sil", fmt(clusteringLeader?.silhouette, 4));
  setText("overview-clu-model", clusteringLeader ? `${title(clusteringLeader.algorithm)} / ${clusteringLeader.variant}` : "—");
  setText("overview-schema", `${fmtInt(summary.rows)} x ${summary.columns || "—"}`);

  if (audit.rows) {
    setText(
      "overview-split",
      `${fmtInt(audit.rows.train)} / ${fmtInt(audit.rows.validation)} / ${fmtInt(audit.rows.test)}`
    );
  } else {
    setText("overview-split", "—");
  }
  const baselineCount =
    (data.regression?.validation || []).filter((row) => row.variant === "baseline").length +
    (data.classification?.validation || []).filter((row) => row.variant === "baseline").length +
    (data.clustering?.comparison || []).filter((row) => row.variant === "baseline").length;
  setText("overview-baselines", `${baselineCount} saved`);
  setText("overview-leakage", audit.overlap === 0 ? "0 overlap" : "audited");

  const statusText = SERVER_RUNNING
    ? "live prediction server connected"
    : "offline snapshot - run `python main.py gui --serve` for live predictions";
  setText("overview-status-text", statusText);
  const dot = byId("overview-status-dot");
  if (dot) dot.style.background = SERVER_RUNNING ? "var(--green)" : "var(--amber)";
}

function renderDataset(data) {
  const dataset = data.dataset || {};
  const summary = dataset.summary || {};
  const audit = data.classification?.audit || {};
  setText(
    "dataset-lead",
    `H2 City Hotel has ${fmtInt(summary.rows)} raw bookings and ${fmtInt(summary.columns)} source variables. ` +
      `The cleaning audit keeps ${fmtInt(audit.retained)} rows after duplicate and validity checks.`
  );
  renderCards(byId("dataset-cards"), [
    { label: "RAW ROWS", value: fmtInt(summary.rows), note: "City Hotel bookings" },
    { label: "VARIABLES", value: fmtInt(summary.columns), note: "original source labels" },
    { label: "DUPLICATE ROWS", value: fmtInt(summary.duplicate_rows), note: `${fmt(summary.duplicate_percentage, 2)}% of raw rows` },
    { label: "MISSING CELLS", value: fmtInt(summary.missing_cells), note: "before normalization" },
    { label: "ADR RANGE", value: `${fmt(summary.ADR_min, 2)} - ${fmt(summary.ADR_max, 2)}`, note: "raw target values" },
    { label: "CANCELLATION RATE", value: fmtPct(summary.cancellation_rate), note: "raw target balance", featured: true },
  ]);

  renderTable(
    byId("dataset-missing"),
    [
      { key: "name", label: "Column" },
      { key: "missing_count", label: "Missing", numeric: true, format: (v) => fmtInt(v) },
    ],
    dataset.missing || [],
    { rowClass: (row) => (row.missing_count ? "" : "row-muted") }
  );

  const auditRows = [
    { metric: "Raw rows", value: fmtInt(audit.raw) },
    { metric: "Raw duplicate rows", value: fmtInt(audit.raw_duplicates) },
    { metric: "Invalid rows removed", value: fmtInt(audit.invalid) },
    { metric: "Valid duplicates removed", value: fmtInt(audit.valid_duplicates) },
    { metric: "Retained rows", value: fmtInt(audit.retained) },
    { metric: "Predictor groups", value: fmtInt(audit.groups) },
    { metric: "Conflicting-outcome groups", value: fmtInt(audit.conflicting_groups) },
    { metric: "Cross-partition group overlap", value: fmtInt(audit.overlap) },
    { metric: "Split rows (train / val / test)", value: audit.rows ? `${fmtInt(audit.rows.train)} / ${fmtInt(audit.rows.validation)} / ${fmtInt(audit.rows.test)}` : "—" },
    { metric: "Cancellations (train / val / test)", value: audit.cancellations ? `${fmtInt(audit.cancellations.train)} / ${fmtInt(audit.cancellations.validation)} / ${fmtInt(audit.cancellations.test)}` : "—" },
  ];
  renderTable(
    byId("dataset-clean-audit"),
    [
      { key: "metric", label: "Cleaning metric" },
      { key: "value", label: "Value", numeric: true },
    ],
    auditRows
  );

  renderTable(
    byId("dataset-numeric"),
    [
      { key: "name", label: "Column" },
      { key: "count", label: "Count", numeric: true, format: (v) => fmt(v, 0) },
      { key: "mean", label: "Mean", numeric: true, format: (v) => fmt(v, 3) },
      { key: "std", label: "Std", numeric: true, format: (v) => fmt(v, 3) },
      { key: "min", label: "Min", numeric: true, format: (v) => fmt(v, 3) },
      { key: "50%", label: "Median", numeric: true, format: (v) => fmt(v, 3) },
      { key: "max", label: "Max", numeric: true, format: (v) => fmt(v, 3) },
    ],
    dataset.numeric_summary || []
  );

  renderTable(
    byId("dataset-cardinality"),
    [
      { key: "name", label: "Column" },
      { key: "unique_values", label: "Unique values", numeric: true, format: (v) => fmtInt(v) },
    ],
    dataset.cardinality || []
  );

  renderPlots(byId("dataset-plot"), [
    { title: "H2 EDA overview", path: dataset.plots?.overview },
  ]);
}

function regressionCombos(regression) {
  const rows = [...(regression.validation || []), ...(regression.test || [])];
  const seen = new Set();
  const combos = [];
  for (const row of rows) {
    const key = `${row.model}::${row.variant}`;
    if (!row.model || !row.variant || seen.has(key)) continue;
    seen.add(key);
    const validationRow = (regression.validation || []).find(
      (item) => item.model === row.model && item.variant === row.variant
    );
    combos.push({
      model: row.model,
      variant: row.variant,
      artifact_exists: Boolean(validationRow?.artifact_exists ?? row.artifact_exists),
    });
  }
  return combos;
}

function renderRegression(data) {
  const regression = data.regression || {};
  const rows = regression.validation || [];
  const testRows = regression.test || [];
  const leader = regression.leader || null;
  const finalized = regression.selection_status === "finalized";
  const missingTestRows = rows.filter(
    (row) => !testRows.some((testRow) => testRow.model === row.model && testRow.variant === row.variant)
  );

  setText(
    "regression-lead",
    leader
      ? `${finalized ? "Selected regression model" : "Validation leader (selection not finalized)"}: ` +
          `${title(leader.model)} / ${leader.variant}. ${regression.selection_criterion || ""}`
      : "No regression metrics were found under outputs/regression."
  );

  renderCards(byId("regression-cards"), [
    { label: "RMSE", value: fmt(leader?.RMSE, 3), note: leader ? `${title(leader.model)} / ${leader.variant}` : "validation leader" },
    { label: "MAE", value: fmt(leader?.MAE, 3), note: "average absolute error" },
    { label: "R2", value: fmt(leader?.R2, 4), note: "validation score", featured: true },
    { label: "CV RMSE", value: fmt(leader?.cv_rmse, 3), note: leader?.cv_folds ? `${leader.cv_folds} folds` : "search result" },
  ]);

  renderTable(
    byId("regression-table"),
    [
      { key: "model", label: "Model", format: (v) => title(v) },
      { key: "variant", label: "Variant", format: (v) => v || "—" },
      { key: "MAE", label: "MAE", numeric: true, format: (v) => fmt(v, 3) },
      { key: "RMSE", label: "RMSE", numeric: true, format: (v) => fmt(v, 3) },
      { key: "R2", label: "R2", numeric: true, format: (v) => fmt(v, 4) },
      { key: "cv_rmse", label: "CV RMSE", numeric: true, format: (v) => fmt(v, 3) },
      {
        key: "artifact_exists",
        label: "Artifact",
        render: (row) => h("span", {
          class: row.artifact_exists ? "status-ready" : "status-missing",
          text: row.artifact_exists ? "ready" : "missing",
        }),
      },
    ],
    rows,
    {
      empty: "No regression validation metrics were found.",
      rowClass: (row) => (leader && row.model === leader.model && row.variant === leader.variant ? "row-selected" : ""),
    }
  );

  renderTuningCards(
    byId("regression-tuning"),
    rows.filter((row) => row.variant === "tuned")
  );

  if (testRows.length) {
    renderTable(
      byId("regression-test"),
      [
        { key: "model", label: "Model", format: (v) => title(v) },
        { key: "variant", label: "Variant", format: (v) => v || "—" },
        { key: "MAE", label: "MAE", numeric: true, format: (v) => fmt(v, 3) },
        { key: "RMSE", label: "RMSE", numeric: true, format: (v) => fmt(v, 3) },
        { key: "R2", label: "R2", numeric: true, format: (v) => fmt(v, 4) },
        { key: "artifact_path", label: "Artifact path", format: (v) => v || "—" },
      ],
      testRows
    );
    if (missingTestRows.length) {
      byId("regression-test").append(
        h("p", {
          class: "empty-state",
          text: `No locked-test metrics saved for: ${missingTestRows
            .map((row) => `${title(row.model)} / ${row.variant}`)
            .join(", ")}. Run \`python main.py evaluate --task regression --model all --variant tuned\` after the tuned artifacts exist locally.`,
        })
      );
    }
  } else {
    byId("regression-test").replaceChildren(
      h("p", {
        class: "empty-state",
        text: "No locked-test regression evaluation files were found. Run `python main.py evaluate --task regression --model all --variant baseline`.",
      })
    );
  }
}

function classificationCombos(classification) {
  const rows = [...(classification.validation || []), ...(classification.test || [])];
  const seen = new Set();
  const combos = [];
  for (const row of rows) {
    const key = `${row.model}::${row.variant}`;
    if (!row.model || !row.variant || seen.has(key)) continue;
    seen.add(key);
    const validationRow = (classification.validation || []).find(
      (item) => item.model === row.model && item.variant === row.variant
    );
    combos.push({
      model: row.model,
      variant: row.variant,
      artifact_exists: Boolean(validationRow?.artifact_exists ?? row.artifact_exists),
    });
  }
  return combos;
}

function renderClassification(data) {
  const classification = data.classification || {};
  const validation = classification.validation || [];
  const testRows = classification.test || [];
  const selected = classification.selected || null;
  const selectedTest = classification.selected_test || null;
  const audit = classification.audit || {};
  const selectedKey = selected ? `${selected.model}::${selected.variant}` : "";

  setText(
    "classification-lead",
    selected
      ? `Selected model: ${title(selected.model)} / ${selected.variant}. ${selected.criterion || "Selected using validation metrics."}`
      : "No selected classification model file was found."
  );
  setText(
    "classification-selected",
    selected
      ? `Deployment choice: ${title(selected.model)} / ${selected.variant} (${selected.criterion || "validation selection"}). Test metrics are reported on the locked partition.`
      : "Run compare/finalize to create selected_model.json."
  );

  const scoreRow = selectedTest || validation.find((row) => `${row.model}::${row.variant}` === selectedKey);
  const scoreKeys = ["accuracy", "precision", "recall", "f1", "roc_auc"];
  renderCards(
    byId("classification-scores"),
    scoreKeys.map((key) => ({
      label: key.toUpperCase().replace("_", "-"),
      value: key === "roc_auc" ? fmt(scoreRow?.[key], 3) : fmtPct(scoreRow?.[key]),
      note: selectedTest ? "locked test set" : "validation",
      featured: key === "f1",
    }))
  );

  renderTable(
    byId("classification-validation-table"),
    [
      { key: "model", label: "Model", format: (v) => title(v) },
      { key: "variant", label: "Variant" },
      { key: "cv_f1_mean", label: "CV F1", numeric: true, format: (v) => fmt(v, 4) },
      { key: "accuracy", label: "Accuracy", numeric: true, format: (v) => fmt(v, 4) },
      { key: "precision", label: "Precision", numeric: true, format: (v) => fmt(v, 4) },
      { key: "recall", label: "Recall", numeric: true, format: (v) => fmt(v, 4) },
      { key: "f1", label: "F1", numeric: true, format: (v) => fmt(v, 4) },
      { key: "roc_auc", label: "ROC-AUC", numeric: true, format: (v) => fmt(v, 4) },
      { key: "average_precision", label: "Avg precision", numeric: true, format: (v) => fmt(v, 4) },
    ],
    validation,
    {
      empty: "No validation comparison table was found.",
      rowClass: (row) => (`${row.model}::${row.variant}` === selectedKey ? "row-selected" : ""),
    }
  );

  renderTuningCards(
    byId("classification-tuning"),
    validation.filter((row) => row.variant === "tuned")
  );

  renderTable(
    byId("classification-test-table"),
    [
      { key: "model", label: "Model", format: (v) => title(v) },
      { key: "variant", label: "Variant" },
      { key: "accuracy", label: "Accuracy", numeric: true, format: (v) => fmt(v, 4) },
      { key: "precision", label: "Precision", numeric: true, format: (v) => fmt(v, 4) },
      { key: "recall", label: "Recall", numeric: true, format: (v) => fmt(v, 4) },
      { key: "f1", label: "F1", numeric: true, format: (v) => fmt(v, 4) },
      { key: "roc_auc", label: "ROC-AUC", numeric: true, format: (v) => fmt(v, 4) },
      { key: "average_precision", label: "Avg precision", numeric: true, format: (v) => fmt(v, 4) },
    ],
    testRows,
    {
      empty: "No frozen test comparison table was found.",
      rowClass: (row) => (`${row.model}::${row.variant}` === selectedKey ? "row-selected" : ""),
    }
  );

  renderTable(
    byId("classification-reduction-table"),
    [
      { key: "model", label: "Model", format: (v) => title(v) },
      { key: "representation", label: "Representation" },
      { key: "components", label: "Components", numeric: true, format: (v) => fmt(v, 0) },
      { key: "explained_variance", label: "Variance", numeric: true, format: (v) => (v === null || v === undefined ? "—" : fmtPct(v, 2)) },
      { key: "cv_f1_mean", label: "CV F1", numeric: true, format: (v) => fmt(v, 4) },
      { key: "f1", label: "Val F1", numeric: true, format: (v) => fmt(v, 4) },
      { key: "roc_auc", label: "AUC", numeric: true, format: (v) => fmt(v, 4) },
    ],
    classification.pca_lda || [],
    { empty: "No PCA/LDA comparison table was found." }
  );

  const matrixValues = selectedTest?.confusion_matrix?.flat?.() || [];
  document.querySelectorAll("#classification-matrix strong").forEach((node, index) => {
    node.textContent = matrixValues[index] !== undefined ? fmtInt(matrixValues[index]) : "—";
  });
  setText(
    "split",
    selectedTest ? `Test set / ${fmtInt(audit.rows?.test)} bookings` : "No selected test evaluation yet"
  );

  const comparison = byId("comparison");
  comparison.replaceChildren(
    ...validation.map((row) =>
      h(
        "div",
        { class: "locked-row" },
        h("span", { text: `${title(row.model)} / ${row.variant}` }),
        h("b", { text: fmt(row.f1, 4) }),
        h("span", { text: `AUC ${fmt(row.roc_auc, 3)}` })
      )
    )
  );

  const plotTitles = {
    confusion_matrix: "Confusion matrices",
    roc_curve: "ROC curves",
    precision_recall_curve: "Precision-recall curves",
    model_comparison: "Validation model comparison",
    pca_lda_comparison: "PCA / LDA comparison",
  };
  renderPlots(
    byId("classification-plots"),
    Object.entries(classification.plots || {}).map(([name, path]) => ({
      title: plotTitles[name] || title(name),
      path,
    }))
  );
}

function clusteringConfig(row) {
  const params = row.best_search?.params || row.configuration || {};
  const picked = {};
  for (const key of ["n_clusters", "n_components", "linkage", "covariance_type"]) {
    if (params[key] !== undefined && params[key] !== null) picked[key] = params[key];
  }
  return formatParams(picked);
}

function renderClustering(data) {
  const clustering = data.clustering || {};
  const comparison = clustering.comparison || [];
  const leader = clustering.leader || null;

  setText(
    "clustering-lead",
    leader
      ? `Best tuned internal-metric result: ${title(leader.algorithm)} (${leader.variant}) with Silhouette ${fmt(leader.silhouette, 4)}. ${clustering.selection_criterion || ""}`
      : "No clustering comparison results were found."
  );

  renderCards(byId("clustering-cards"), [
    { label: "SILHOUETTE", value: fmt(leader?.silhouette, 4), note: leader ? `${title(leader.algorithm)} / ${leader.variant}` : "tuned leader", featured: true },
    { label: "DAVIES-BOULDIN", value: fmt(leader?.davies_bouldin, 4), note: "lower is better" },
    { label: "CLUSTERS", value: fmt(leader?.n_clusters, 0), note: "selected configuration" },
    { label: "ROWS FITTED", value: fmtInt(leader?.rows_fitted), note: leader?.sample_size ? "representative sample" : "full cleaned data" },
  ]);

  renderTable(
    byId("clustering-table"),
    [
      { key: "algorithm", label: "Algorithm", format: (v) => title(v) },
      { key: "variant", label: "Variant" },
      { key: "n_clusters", label: "Clusters", numeric: true, format: (v) => fmt(v, 0) },
      { key: "silhouette", label: "Silhouette", numeric: true, format: (v) => fmt(v, 4) },
      { key: "davies_bouldin", label: "Davies-Bouldin", numeric: true, format: (v) => fmt(v, 4) },
      { key: "min_cluster_fraction", label: "Min share", numeric: true, format: (v) => fmtPct(v) },
      { key: "rows_fitted", label: "Rows fitted", numeric: true, format: (v) => fmtInt(v) },
      { key: "configuration", label: "Configuration", value: (row) => clusteringConfig(row) },
    ],
    comparison,
    {
      empty: "No clustering comparison results were found.",
      rowClass: (row) =>
        leader && row.algorithm === leader.algorithm && row.variant === leader.variant
          ? "row-selected"
          : "",
    }
  );

  const tunedRows = comparison.filter((row) => row.variant === "tuned");
  renderTuningCards(byId("clustering-tuning"), tunedRows, (row) => {
    const topRows = clustering.search_top?.[row.algorithm] || [];
    if (!topRows.length) return null;
    const clusterKey = topRows.some((item) => item.param_n_clusters !== undefined)
      ? "param_n_clusters"
      : "param_n_components";
    const groupKey = topRows.some((item) => item.param_linkage !== undefined)
      ? "param_linkage"
      : topRows.some((item) => item.param_covariance_type !== undefined)
        ? "param_covariance_type"
        : null;
    const columns = [
      { key: clusterKey, label: "Clusters", numeric: true, format: (v) => fmt(v, 0) },
    ];
    if (groupKey) {
      columns.push({ key: groupKey, label: groupKey.replace("param_", ""), format: (v) => v ?? "—" });
    }
    columns.push(
      { key: "silhouette", label: "Silhouette", numeric: true, format: (v) => fmt(v, 4) },
      { key: "davies_bouldin", label: "DB", numeric: true, format: (v) => fmt(v, 4) },
      { key: "valid", label: "Valid" },
      { key: "selected", label: "Selected" }
    );
    const tableContainer = h("div", {});
    renderTable(tableContainer, columns, topRows, {
      rowClass: (row) => (row.selected ? "row-selected" : row.valid ? "" : "row-muted"),
    });
    return h(
      "details",
      {},
      h("summary", { text: `Top ${topRows.length} search candidates` }),
      tableContainer
    );
  });

  const profileMap = clustering.profiles || {};
  const profileKeys = Object.keys(profileMap);
  const profileSelect = byId("clustering-profile-algorithm");
  if (profileKeys.length) {
    const preferredKey = leader ? `${leader.algorithm}/${leader.variant}` : profileKeys[0];
    profileSelect.replaceChildren(
      ...profileKeys.map((key) => h("option", { value: key, text: `${title(key.split("/")[0])} / ${key.split("/")[1]}` }))
    );
    profileSelect.value = profileMap[preferredKey] ? preferredKey : profileKeys[0];
    const renderProfiles = () => {
      const rows = profileMap[profileSelect.value] || [];
      if (!rows.length) {
        byId("clustering-profiles").replaceChildren(h("p", { class: "empty-state", text: "No profile rows available." }));
        return;
      }
      const keys = Object.keys(rows[0]);
      const columns = keys.map((key) => ({
        key,
        label: fieldLabel(key),
        numeric: typeof rows[0][key] === "number",
        format: (value) => {
          if (PROFILE_PERCENT_FIELDS.has(key)) return fmtPct(value, 2);
          return typeof value === "number" ? fmt(value, 4) : value;
        },
      }));
      renderTable(byId("clustering-profiles"), columns, rows);
    };
    profileSelect.onchange = renderProfiles;
    renderProfiles();
  } else {
    profileSelect.replaceChildren();
    byId("clustering-profiles").replaceChildren(h("p", { class: "empty-state", text: "No cluster profile files found." }));
  }

  const plotEntries = [];
  for (const algorithm of ["kmeans", "agglomerative", "gmm"]) {
    const algorithmPlots = clustering.plots?.[algorithm] || {};
    for (const [name, path] of Object.entries(algorithmPlots)) {
      const label = name === "baseline_pca"
        ? "baseline PCA projection"
        : name === "tuned_pca"
          ? "tuned PCA projection"
          : name;
      plotEntries.push({ title: `${title(algorithm)} - ${label}`, path });
    }
  }
  renderPlots(byId("clustering-plots"), plotEntries);
}

function renderAudit(data) {
  const audit = data.classification?.audit || {};
  const rows = [
    { metric: "Raw rows", value: fmtInt(audit.raw) },
    { metric: "Raw duplicate rows", value: fmtInt(audit.raw_duplicates) },
    { metric: "Invalid rows removed", value: fmtInt(audit.invalid) },
    { metric: "Valid duplicate rows removed", value: fmtInt(audit.valid_duplicates) },
    { metric: "Retained rows", value: fmtInt(audit.retained) },
    { metric: "Predictor groups", value: fmtInt(audit.groups) },
    { metric: "Groups with conflicting outcomes", value: fmtInt(audit.conflicting_groups) },
    { metric: "Cross-partition group overlap", value: fmtInt(audit.overlap) },
    {
      metric: "Train / validation / test rows",
      value: audit.rows
        ? `${fmtInt(audit.rows.train)} / ${fmtInt(audit.rows.validation)} / ${fmtInt(audit.rows.test)}`
        : "—",
    },
    {
      metric: "Train / validation / test cancellations",
      value: audit.cancellations
        ? `${fmtInt(audit.cancellations.train)} / ${fmtInt(audit.cancellations.validation)} / ${fmtInt(audit.cancellations.test)}`
        : "—",
    },
  ];
  renderTable(
    byId("audit-details"),
    [
      { key: "metric", label: "Audit item" },
      { key: "value", label: "Value", numeric: true },
    ],
    rows
  );
}

function buildFieldInputs(container, prefix, numericFields, categoricalFields, sample) {
  const fields = [
    ...numericFields.map((name) => ({ name, numeric: true })),
    ...categoricalFields.map((name) => ({ name, numeric: false })),
  ];
  container.replaceChildren(
    ...fields.map(({ name, numeric }) => {
      const id = `${prefix}-${name}`;
      const rawValue = sample?.[name];
      const value = rawValue === null || rawValue === undefined ? "" : String(rawValue);
      const input = numeric
        ? h("input", { id, name, type: "number", step: "any", value })
        : h("input", { id, name, type: "text", value, list: `${id}-options`, autocomplete: "off" });
      const label = h("label", { for: id, text: fieldLabel(name) });
      const children = [label, input];
      if (!numeric) {
        const options = FIELD_OPTIONS[name] || [];
        children.push(
          h("datalist", { id: `${id}-options` }, options.map((option) => h("option", { value: option })))
        );
      }
      return h("div", { class: "field" }, ...children);
    })
  );
}

function collectBooking(container, numericFields) {
  const numericSet = new Set(numericFields);
  const booking = {};
  container.querySelectorAll("[name]").forEach((input) => {
    const name = input.name;
    if (!name || name === "model" || name === "variant") return;
    const value = input.value;
    if (value === "") booking[name] = null;
    else booking[name] = numericSet.has(name) ? Number(value) : value;
  });
  return booking;
}

function setSelectOptions(select, options, selectedValue) {
  select.replaceChildren(
    ...options.map((option) =>
      h("option", {
        value: option.value,
        text: option.label,
        disabled: option.disabled,
        title: option.title,
      })
    )
  );
  const requested = options.find(
    (option) => option.value === selectedValue && !option.disabled
  );
  const firstEnabled = options.find((option) => !option.disabled);
  if (requested) {
    select.value = requested.value;
  } else if (firstEnabled) {
    select.value = firstEnabled.value;
  } else if (options.length) {
    select.value = options[0].value;
  }
}

function setupRegressionForm(data) {
  const combos = regressionCombos(data.regression || {});
  const leader = data.regression?.leader;
  const preferredKey = leader ? `${leader.model}::${leader.variant}` : "";
  const preferred = combos.find((combo) => `${combo.model}::${combo.variant}` === preferredKey && combo.artifact_exists)
    || combos.find((combo) => combo.artifact_exists)
    || combos.find((combo) => `${combo.model}::${combo.variant}` === preferredKey)
    || combos[0];
  const modelSelect = byId("regression-model");
  const variantSelect = byId("regression-variant");
  const models = [...new Set(combos.map((combo) => combo.model))];

  const syncVariants = (preferredVariant = variantSelect.value) => {
    const model = modelSelect.value;
    const variants = combos.filter((combo) => combo.model === model);
    setSelectOptions(
      variantSelect,
      variants.map((combo) => ({
        value: combo.variant,
        label: `${combo.variant}${combo.artifact_exists ? "" : " (not trained)"}`,
        disabled: !combo.artifact_exists,
        title: combo.artifact_exists ? undefined : "Artifact is not available locally. Train or tune this variant first.",
      })),
      preferredVariant
    );
  };

  if (preferred) {
    setSelectOptions(
      modelSelect,
      models.map((model) => ({ value: model, label: title(model) })),
      preferred.model
    );
    modelSelect.onchange = () => syncVariants();
    syncVariants(preferred.variant);
  } else {
    setSelectOptions(modelSelect, [], "");
    setSelectOptions(variantSelect, [], "");
  }

  const fieldSets = data.field_sets || {};
  const numericFields = fieldSets.regression_numeric || [];
  const categoricalFields = fieldSets.regression_categorical || [];
  buildFieldInputs(
    byId("regression-fields"),
    "reg",
    numericFields,
    categoricalFields,
    data.sample_booking || {}
  );

  const form = byId("regression-form");
  const submit = byId("regression-submit");
  const answer = byId("regression-answer");
  if (!SERVER_RUNNING) {
    submit.disabled = true;
    answer.textContent = "Offline snapshot: run `python main.py gui --serve` to enable live ADR prediction.";
  }
  form.onsubmit = async (event) => {
    event.preventDefault();
    if (!SERVER_RUNNING) return;
    submit.disabled = true;
    answer.classList.remove("error");
    answer.textContent = "Predicting ADR...";
    try {
      const booking = collectBooking(byId("regression-fields"), numericFields);
      const response = await fetch("/api/predict/regression", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model: modelSelect.value,
          variant: variantSelect.value,
          booking,
        }),
      });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.error || `Request failed (${response.status})`);
      const prediction = payload.predictions?.[0];
      answer.textContent =
        `Predicted ADR: ${fmt(prediction, 2)}\n` +
        `Model: ${title(payload.model)} / ${payload.variant}\n` +
        "Source: saved regression pipeline (no fitting).";
    } catch (error) {
      answer.classList.add("error");
      answer.textContent = `Prediction failed: ${error.message}`;
    } finally {
      submit.disabled = false;
    }
  };
}

function setupClassificationForm(data) {
  const combos = classificationCombos(data.classification || {});
  const selected = data.classification?.selected;
  const preferredKey = selected ? `${selected.model}::${selected.variant}` : "";
  const preferred = combos.find((combo) => `${combo.model}::${combo.variant}` === preferredKey && combo.artifact_exists)
    || combos.find((combo) => combo.artifact_exists)
    || combos.find((combo) => `${combo.model}::${combo.variant}` === preferredKey)
    || combos[0];
  const modelSelect = byId("classification-model");
  const variantSelect = byId("classification-variant");
  const models = [...new Set(combos.map((combo) => combo.model))];

  const syncVariants = (preferredVariant = variantSelect.value) => {
    const model = modelSelect.value;
    const variants = combos.filter((combo) => combo.model === model);
    setSelectOptions(
      variantSelect,
      variants.map((combo) => ({
        value: combo.variant,
        label: `${combo.variant}${combo.artifact_exists ? "" : " (not trained)"}`,
        disabled: !combo.artifact_exists,
        title: combo.artifact_exists ? undefined : "Artifact is not available locally. Train or tune this variant first.",
      })),
      preferredVariant
    );
  };

  if (preferred) {
    setSelectOptions(
      modelSelect,
      models.map((model) => ({ value: model, label: title(model) })),
      preferred.model
    );
    modelSelect.onchange = () => syncVariants();
    syncVariants(preferred.variant);
  } else {
    setSelectOptions(modelSelect, [], "");
    setSelectOptions(variantSelect, [], "");
  }

  const fieldSets = data.field_sets || {};
  const numericFields = fieldSets.classification_numeric || [];
  const categoricalFields = fieldSets.classification_categorical || [];
  buildFieldInputs(
    byId("classification-fields"),
    "cls",
    numericFields,
    categoricalFields,
    data.sample_booking || {}
  );

  const form = byId("classification-form");
  const submit = byId("classification-submit");
  const answer = byId("classification-answer");
  const csv = byId("csv");
  const csvHelp = byId("csv-help");
  const csvAnswer = byId("csv-answer");

  if (!SERVER_RUNNING) {
    submit.disabled = true;
    csv.hidden = true;
    answer.textContent = "Offline snapshot: run `python main.py gui --serve` to enable live cancellation prediction.";
    csvHelp.textContent = "CSV upload and form prediction require `python main.py gui --serve`.";
    csvAnswer.textContent = "Offline snapshot - no live inference.";
  } else {
    csv.hidden = false;
    csvHelp.textContent = selected
      ? `CSV predictions use the selected deployment model (${title(selected.model)} / ${selected.variant}). Upload a CSV with any number of bookings (up to 10 MiB).`
      : "Upload a CSV with any number of bookings (up to 10 MiB).";
    csvAnswer.textContent = "";
  }

  form.onsubmit = async (event) => {
    event.preventDefault();
    if (!SERVER_RUNNING) return;
    submit.disabled = true;
    answer.classList.remove("error");
    answer.textContent = "Predicting cancellation...";
    try {
      const booking = collectBooking(byId("classification-fields"), numericFields);
      const response = await fetch("/api/predict/classification", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model: modelSelect.value,
          variant: variantSelect.value,
          rows: [booking],
        }),
      });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.error || `Request failed (${response.status})`);
      const result = payload.predictions?.[0];
      answer.textContent =
        `Prediction: ${result?.Prediction ?? "—"}\n` +
        `Cancellation probability: ${fmtPct(result?.CancellationProbability, 2)}\n` +
        `Model: ${title(payload.model)} / ${payload.variant}\n` +
        "Source: saved classification pipeline (no fitting).";
    } catch (error) {
      answer.classList.add("error");
      answer.textContent = `Prediction failed: ${error.message}`;
    } finally {
      submit.disabled = false;
    }
  };

  csv.onchange = async () => {
    if (!csv.files.length) return;
    csvAnswer.classList.remove("error");
    csvAnswer.textContent = "Predicting CSV...";
    try {
      const response = await fetch("/predict", { method: "POST", body: csv.files[0] });
      const payload = await response.json();
      if (!response.ok) throw new Error(Array.isArray(payload) ? "Request failed" : payload.error || `Request failed (${response.status})`);
      if (!Array.isArray(payload)) throw new Error(payload.error || "Unexpected response");
      csvAnswer.textContent = payload
        .map((row, index) =>
          `${index + 1}. ${row.Prediction} - ${fmtPct(row.CancellationProbability, 2)} cancellation risk`
        )
        .join("\n");
    } catch (error) {
      csvAnswer.classList.add("error");
      csvAnswer.textContent = `CSV prediction failed: ${error.message}`;
    }
  };
}

function setupModelVariantSelects(combos, preferred, modelSelect, variantSelect) {
  const models = [...new Set(combos.map((combo) => combo.model))];
  const syncVariants = (preferredVariant = variantSelect.value) => {
    const model = modelSelect.value;
    const variants = combos.filter((combo) => combo.model === model);
    setSelectOptions(
      variantSelect,
      variants.map((combo) => ({
        value: combo.variant,
        label: `${combo.variant}${combo.artifact_exists ? "" : " (not trained)"}`,
        disabled: !combo.artifact_exists,
        title: combo.artifact_exists ? undefined : "Artifact is not available locally. Train or tune this variant first.",
      })),
      preferredVariant
    );
  };
  if (preferred) {
    setSelectOptions(
      modelSelect,
      models.map((model) => ({ value: model, label: title(model) })),
      preferred.model
    );
    modelSelect.onchange = () => syncVariants();
    syncVariants(preferred.variant);
  } else {
    setSelectOptions(modelSelect, [], "");
    setSelectOptions(variantSelect, [], "");
  }
}

function renderTestcaseHistory() {
  renderTable(
    byId("testcase-history"),
    [
      { key: "id", label: "Case", numeric: true },
      { key: "LeadTime", label: "Lead time", numeric: true },
      { key: "MarketSegment", label: "Market segment" },
      { key: "ADR", label: "Predicted ADR", numeric: true, format: (value) => fmt(value, 2) },
      { key: "Prediction", label: "Cancellation" },
      { key: "CancellationProbability", label: "Cancel prob.", numeric: true, format: (value) => fmtPct(value, 2) },
      { key: "models", label: "Models" },
    ],
    TESTCASE_HISTORY,
    { empty: "No live test cases have been run yet. Fill the form above and click Run live prediction." }
  );
}

function renderTestcaseBatch(rows) {
  renderTable(
    byId("testcase-batch-results"),
    [
      { key: "row", label: "Row", numeric: true },
      { key: "ADR", label: "Predicted ADR", numeric: true, format: (value) => fmt(value, 2) },
      { key: "Prediction", label: "Cancellation" },
      { key: "CancellationProbability", label: "Cancel prob.", numeric: true, format: (value) => fmtPct(value, 2) },
    ],
    rows,
    { empty: "No batch predictions yet. Upload a CSV above to run the saved pipelines." }
  );
}

function resetTestcaseCards() {
  setText("testcase-regression-value", "—");
  setText("testcase-regression-note", "—");
  setText("testcase-classification-value", "—");
  setText("testcase-classification-note", "—");
}

function setupTestcasesPage(data) {
  const fieldSets = data.field_sets || {};
  const regCombos = regressionCombos(data.regression || {});
  const clsCombos = classificationCombos(data.classification || {});
  const regLeader = data.regression?.leader;
  const regPreferredKey = regLeader ? `${regLeader.model}::${regLeader.variant}` : "";
  const regPreferred = regCombos.find((combo) => `${combo.model}::${combo.variant}` === regPreferredKey && combo.artifact_exists)
    || regCombos.find((combo) => combo.artifact_exists)
    || regCombos.find((combo) => `${combo.model}::${combo.variant}` === regPreferredKey)
    || regCombos[0];
  const selected = data.classification?.selected;
  const clsPreferredKey = selected ? `${selected.model}::${selected.variant}` : "";
  const clsPreferred = clsCombos.find((combo) => `${combo.model}::${combo.variant}` === clsPreferredKey && combo.artifact_exists)
    || clsCombos.find((combo) => combo.artifact_exists)
    || clsCombos.find((combo) => `${combo.model}::${combo.variant}` === clsPreferredKey)
    || clsCombos[0];

  const regModelSelect = byId("testcase-regression-model");
  const regVariantSelect = byId("testcase-regression-variant");
  const clsModelSelect = byId("testcase-classification-model");
  const clsVariantSelect = byId("testcase-classification-variant");
  setupModelVariantSelects(regCombos, regPreferred, regModelSelect, regVariantSelect);
  setupModelVariantSelects(clsCombos, clsPreferred, clsModelSelect, clsVariantSelect);

  const numericFields = [
    ...new Set([
      ...(fieldSets.regression_numeric || []),
      ...(fieldSets.classification_numeric || []),
    ]),
  ];
  const categoricalFields = [
    ...new Set([
      ...(fieldSets.regression_categorical || []),
      ...(fieldSets.classification_categorical || []),
    ]),
  ];
  const fieldsContainer = byId("testcase-fields");
  const fillFields = () => {
    buildFieldInputs(
      fieldsContainer,
      "testcase",
      numericFields,
      categoricalFields,
      data.sample_booking || {}
    );
  };
  fillFields();

  const form = byId("testcase-form");
  const submit = byId("testcase-submit");
  const reset = byId("testcase-reset");
  const clearHistory = byId("testcase-clear-history");
  const status = byId("testcase-status");
  const csv = byId("testcase-csv");
  const csvStatus = byId("testcase-csv-status");
  const resultsLead = byId("testcase-results-lead");

  const resetResults = () => {
    TESTCASE_HISTORY = [];
    TESTCASE_CASE_ID = 1;
    resetTestcaseCards();
    renderTestcaseHistory();
    renderTestcaseBatch([]);
    csvStatus.textContent = "";
    csvStatus.classList.remove("error");
  };

  if (!SERVER_RUNNING) {
    submit.disabled = true;
    csv.disabled = true;
    csv.hidden = true;
    setText("testcases-lead", "Offline snapshot: run `python main.py gui --serve` to enable live test-case predictions.");
    setText("testcase-status", "Offline snapshot: run `python main.py gui --serve` to enable live test-case predictions.");
    resultsLead.textContent = "Offline snapshot - live results require `python main.py gui --serve`.";
    csvStatus.textContent = "Offline snapshot - batch predictions require `python main.py gui --serve`.";
  } else {
    submit.disabled = false;
    csv.disabled = false;
    csv.hidden = false;
    setText("testcases-lead", "Enter booking-time information below to get an ADR prediction and a cancellation prediction from the saved models.");
    setText("testcase-status", "Ready. Saved model pipelines are loaded only when you run a prediction.");
    resultsLead.textContent = "Each prediction is returned by the loopback server and added to the results table below.";
  }
  renderTestcaseHistory();
  renderTestcaseBatch([]);

  reset.onclick = () => {
    fillFields();
    setText("testcase-status", SERVER_RUNNING
      ? "Sample booking loaded. Ready to run a prediction."
      : "Sample booking loaded. Start the GUI server for live predictions.");
  };
  clearHistory.onclick = () => {
    resetResults();
    setText("testcase-status", SERVER_RUNNING
      ? "Live results cleared. Ready for another test case."
      : "Live results cleared. Start the GUI server for live predictions.");
  };

  form.onsubmit = async (event) => {
    event.preventDefault();
    if (!SERVER_RUNNING) return;
    submit.disabled = true;
    status.classList.remove("error");
    setText("testcase-status", "Running saved regression and classification pipelines...");
    try {
      const booking = collectBooking(byId("testcase-fields"), numericFields);
      const response = await fetch("/api/predict/testcases", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          rows: [booking],
          regression: { model: regModelSelect.value, variant: regVariantSelect.value },
          classification: { model: clsModelSelect.value, variant: clsVariantSelect.value },
        }),
      });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.error || `Request failed (${response.status})`);
      const result = payload.rows?.[0];
      if (!result) throw new Error("Unexpected response shape.");
      const regression = payload.regression || {};
      const classification = payload.classification || {};
      setText("testcase-regression-value", fmt(result.ADR, 2));
      setText(
        "testcase-regression-note",
        `${title(regression.model)} / ${regression.variant} - saved regression pipeline`
      );
      setText(
        "testcase-classification-value",
        `${result.Prediction ?? "—"} (${fmtPct(result.CancellationProbability, 2)})`
      );
      setText(
        "testcase-classification-note",
        `${title(classification.model)} / ${classification.variant} - saved classification pipeline`
      );
      TESTCASE_HISTORY.unshift({
        id: TESTCASE_CASE_ID++,
        LeadTime: booking.LeadTime,
        MarketSegment: booking.MarketSegment,
        ADR: result.ADR,
        Prediction: result.Prediction,
        CancellationProbability: result.CancellationProbability,
        models: `${title(regression.model)}/${regression.variant} + ${title(classification.model)}/${classification.variant}`,
      });
      renderTestcaseHistory();
      setText("testcase-status", "Live prediction complete. Saved pipelines were loaded without fitting.");
    } catch (error) {
      status.classList.add("error");
      setText("testcase-status", `Prediction failed: ${error.message}`);
    } finally {
      submit.disabled = false;
    }
  };

  csv.onchange = async () => {
    if (!csv.files.length || !SERVER_RUNNING) return;
    const file = csv.files[0];
    csvStatus.classList.remove("error");
    setText("testcase-csv-status", `Running batch predictions for ${file.name}...`);
    try {
      const params = new URLSearchParams({
        reg_model: regModelSelect.value,
        reg_variant: regVariantSelect.value,
        cls_model: clsModelSelect.value,
        cls_variant: clsVariantSelect.value,
      });
      const response = await fetch(`/api/predict/testcases/csv?${params.toString()}`, {
        method: "POST",
        body: file,
      });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.error || `Request failed (${response.status})`);
      const rows = payload.rows || [];
      renderTestcaseBatch(rows);
      setText(
        "testcase-csv-status",
        `Predicted ${rows.length} booking${rows.length === 1 ? "" : "s"} with ` +
          `${title(payload.regression?.model)} / ${payload.regression?.variant} and ` +
          `${title(payload.classification?.model)} / ${payload.classification?.variant}.`
      );
    } catch (error) {
      csvStatus.classList.add("error");
      setText("testcase-csv-status", `Batch prediction failed: ${error.message}`);
      renderTestcaseBatch([]);
    } finally {
      csv.value = "";
    }
  };
}

function renderAll(data) {
  renderOverview(data);
  renderDataset(data);
  renderRegression(data);
  renderClassification(data);
  renderClustering(data);
  renderAudit(data);
  setupRegressionForm(data);
  setupClassificationForm(data);
  setupTestcasesPage(data);
}

async function init() {
  bindNavigation();
  let data = window.dashboardData || null;
  if (SERVER_RUNNING) {
    try {
      const response = await fetch("/api/dashboard", { cache: "no-store" });
      if (response.ok) data = await response.json();
    } catch (error) {
      console.warn("Live dashboard data unavailable; using saved snapshot.", error);
    }
  }
  if (!data) {
    setText("overview-status-text", "dashboard data missing - run python main.py gui --serve");
    return;
  }
  DASHBOARD = data;
  renderAll(data);
}

init();
