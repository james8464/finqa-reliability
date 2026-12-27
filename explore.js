"use strict";
(() => {
  const { models, rows, summary } = window.FINQA;
  const modelIds = Object.keys(models);
  const byId = (id) => document.getElementById(id);
  const count = (n) => n.toLocaleString("en-GB");
  const pp = (n) => (n > 0 ? "+" : "") + n.toFixed(2);
  const labels = {
    fixed: "Fix",
    lost: "New error",
    both: "Both pass",
    neither: "Both fail",
    all: "All",
  };
  const outcomes = { "00": "neither", "01": "fixed", 10: "lost", 11: "both" };
  const pageSize = 8;
  const companies = [...new Set(rows.map((row) => row[1]))].sort(
    (a, b) => a - b,
  );
  const input = new URLSearchParams(location.search);
  const model = byId("model");
  const company = byId("company");
  for (const id of modelIds) model.add(new Option(models[id], id));
  company.add(new Option("All 100 companies", "0"));
  for (const id of companies) company.add(new Option("Company " + id, id));
  if (modelIds.includes(input.get("model"))) model.value = input.get("model");
  if (companies.includes(Number(input.get("company"))))
    company.value = Number(input.get("company"));
  const filter = (key) =>
    Object.keys(labels).includes(input.get(key)) ? input.get(key) : "all";
  let from = filter("from"),
    to = filter("to");
  let page = Math.max(1, Math.floor(Number(input.get("page"))) || 1);
  let matches = [];
  if (!input.toString()) {
    from = "fixed";
    to = "both";
  }

  function cell(row, text, heading = false) {
    const el = document.createElement(heading ? "th" : "td");
    if (heading) el.scope = "row";
    el.textContent = text;
    row.append(el);
    return el;
  }

  function pair(row, bits) {
    const td = row.insertCell();
    for (const bit of bits) {
      const span = document.createElement("span");
      span.className = bit === "1" ? "pass" : "fail";
      span.textContent = bit === "1" ? "Pass" : "Fail";
      if (td.childNodes.length) td.append(" / ");
      td.append(span);
    }
  }

  function renderPage() {
    const pages = Math.max(1, Math.ceil(matches.length / pageSize));
    page = Math.min(page, pages);
    const start = pageSize * (page - 1);
    const body = byId("questions").tBodies[0];
    body.replaceChildren();
    for (const { q, c, flags } of matches.slice(start, start + pageSize)) {
      const row = body.insertRow();
      cell(row, q, true);
      cell(row, c);
      pair(row, flags.slice(0, 2));
      pair(row, flags.slice(2));
    }
    const range = matches.length
      ? start +
        1 +
        "–" +
        Math.min(matches.length, start + pageSize) +
        " of " +
        count(matches.length)
      : "No matches";
    byId("page").textContent = range;
    byId("selection").textContent =
      labels[from] + " → " + labels[to] + " · " + range;
    byId("prev").disabled = page === 1;
    byId("next").disabled = page === pages;
    const params = new URLSearchParams({
      model: model.value,
      company: company.value,
      from,
      to,
      page,
    });
    byId("link").href = "?" + params + "#records";
  }

  function selectPair(a, b) {
    from = a;
    to = b;
    page = 1;
    render();
    byId("matrix")
      .querySelector('[aria-pressed="true"]')
      .focus({ preventScroll: true });
  }

  function matrixRow(body, a, subset) {
    const row = body.insertRow();
    cell(row, labels[a], true);
    for (const b of Object.keys(labels)) {
      const n = subset.filter((x) => b === "all" || x.relaxed === b).length;
      const td = row.insertCell();
      if (!n) {
        td.textContent = "0";
        continue;
      }
      const btn = document.createElement("button");
      btn.type = "button";
      if (a !== "all" && b !== "all")
        btn.className = a === b ? "same" : "changed";
      btn.textContent = count(n);
      btn.setAttribute(
        "aria-label",
        n +
          (n === 1 ? " question, primary " : " questions, primary ") +
          labels[a] +
          ", relaxed " +
          labels[b],
      );
      btn.setAttribute("aria-pressed", String(a === from && b === to));
      btn.onclick = () => selectPair(a, b);
      td.append(btn);
    }
  }

  function resultsTable() {
    const stats = summary.filter((s) => s.model === model.value);
    const body = byId("influence").tBodies[0];
    body.replaceChildren();
    for (const [title, display] of [
      ["Every question counts equally", (s) => pp(s.question_pp)],
      ["Every company counts equally", (s) => pp(s.equal_company_pp)],
      [
        "Leave one company out",
        (s) => pp(s.omit_min_pp) + " to " + pp(s.omit_max_pp),
      ],
      [
        "Companies up / tied / down",
        (s) => [s.improved, s.tied, s.declined].join(" / "),
      ],
    ]) {
      const row = body.insertRow();
      cell(row, title, true);
      for (const s of stats) cell(row, display(s));
    }
    byId("context").textContent =
      "These checks use all 100 companies for " +
      models[model.value] +
      ". Each company contributed between 1 and 65 questions. I compared the original change in accuracy with the mean of the 100 company changes.";
  }

  function render() {
    const index = modelIds.indexOf(model.value) + 2;
    const records = rows.map((row) => {
      const flags = row[index];
      return {
        q: row[0],
        c: row[1],
        flags,
        primary: outcomes[flags.slice(0, 2)],
        relaxed: outcomes[flags.slice(2)],
      };
    });
    const selected = records.filter(
      (x) => company.value === "0" || x.c === Number(company.value),
    );
    const changed = selected.filter((x) => x.primary !== x.relaxed).length;
    const scope =
      company.value === "0" ? "All companies" : "Company " + company.value;
    byId("observation").textContent =
      scope +
      " · " +
      models[model.value] +
      ". Changing the tolerance changed the outcome on " +
      changed +
      " of " +
      count(selected.length) +
      (selected.length === 1 ? " question." : " questions.");
    const body = byId("matrix").tBodies[0];
    body.replaceChildren();
    for (const a of Object.keys(labels)) {
      matrixRow(
        body,
        a,
        selected.filter((x) => a === "all" || x.primary === a),
      );
    }
    matches = selected.filter(
      (x) =>
        (from === "all" || x.primary === from) &&
        (to === "all" || x.relaxed === to),
    );
    const lines = [
      "model,question,company,stated,executed,stated_relaxed,executed_relaxed",
    ];
    for (const x of matches)
      lines.push([model.value, x.q, x.c, ...x.flags].join(","));
    const csv = byId("csv");
    csv.hidden = !matches.length;
    csv.href =
      "data:text/csv;charset=utf-8," +
      encodeURIComponent(lines.join("\r\n") + "\r\n");
    csv.download =
      [
        "finqa",
        model.value,
        company.value === "0" ? "all-companies" : "company-" + company.value,
        from,
        to,
      ].join("-") + ".csv";
    renderPage();
    resultsTable();
  }

  function clearSelection() {
    page = 1;
    from = to = "all";
    render();
  }
  model.onchange = company.onchange = clearSelection;
  byId("reset").onclick = () => {
    company.value = "0";
    clearSelection();
  };
  byId("prev").onclick = () => {
    page--;
    renderPage();
  };
  byId("next").onclick = () => {
    page++;
    renderPage();
  };
  render();
  byId("explorer").hidden = false;
})();
