"use strict";
(() => {
  const { models, rows } = window.FINQA;
  const ids = Object.keys(models);
  const el = (id) => document.getElementById(id);
  const params = new URLSearchParams(location.search);
  const groups = ["both", "a", "b", "neither"];
  const colours = ["#36766c", "#365d9b", "#bc6b24", "#acb5c1"];
  const pageSize = 15;
  let offset = 0,
    selected = [],
    headings;
  for (const id of ids) {
    for (const key of ["a", "b"]) el(key).add(new Option(models[id], id));
  }
  for (let i = 1; i <= 100; i++) el("company").add(new Option(i, i));
  function choose(key, value, fallback) {
    el(key).value = value;
    if (el(key).selectedIndex < 0) el(key).value = fallback;
  }
  choose("a", params.get("a"), ids[1]);
  choose("b", params.get("b"), ids[3]);
  choose("score", params.get("score"), "stated");
  choose("rule", params.get("rule"), "primary");
  choose("company", params.get("company"), "all");
  function render(group) {
    const a = el("a").value,
      b = el("b").value;
    const score = el("score").value,
      rule = el("rule").value;
    const company = el("company").value;
    const slot = (rule === "relaxed" ? 2 : 0) + Number(score === "executed");
    const [left, right] = [a, b].map((id) => models[id].split(" ")[0]);
    const labels = ["Both pass", left + " only", right + " only", "Both fail"];
    const counts = [0, 0, 0, 0],
      deltas = new Map();
    const first = ids.indexOf(a) + 2,
      second = ids.indexOf(b) + 2;
    const pairs = rows.map((row) => {
      const x = Number(row[first][slot]),
        y = Number(row[second][slot]);
      const bucket = 3 - 2 * x - y;
      counts[bucket]++;
      deltas.set(row[1], (deltas.get(row[1]) || 0) + x - y);
      return [row[0], row[1], x, y, groups[bucket]];
    });
    const [both, x, y] = counts;
    el("headline").textContent =
      "Only one model passed on " +
      (x + y) +
      " of " +
      rows.length.toLocaleString("en-GB") +
      " questions";
    el("balance").textContent =
      left +
      " passed " +
      (both + x) +
      " and " +
      right +
      " passed " +
      (both + y) +
      ". The gap in their totals was " +
      Math.abs(x - y) +
      ".";
    const d = [...deltas.values()];
    el("companies").textContent =
      "Counting passes within each company, " +
      left +
      " led at " +
      d.filter((v) => v > 0).length +
      ", " +
      right +
      " at " +
      d.filter((v) => v < 0).length +
      " and they tied at " +
      d.filter((v) => v === 0).length +
      ".";
    el("group").replaceChildren(
      new Option("Only one passes", "different"),
      new Option("All questions", "all"),
    );
    groups.forEach((g, i) => el("group").add(new Option(labels[i], g)));
    choose("group", group, "different");
    group = el("group").value;
    el("bar").replaceChildren();
    el("groups").replaceChildren();
    groups.forEach((g, i) => {
      const segment = document.createElement("span");
      segment.style.background = colours[i];
      segment.style.flex = counts[i];
      el("bar").append(segment);
      const btn = document.createElement("button");
      btn.style.setProperty("--tone", colours[i]);
      btn.setAttribute("aria-pressed", String(group === g));
      const count = document.createElement("strong");
      count.textContent = counts[i];
      btn.append(labels[i], count);
      btn.onclick = () => {
        render(g);
        el("groups").children[i].focus();
      };
      el("groups").append(btn);
    });
    selected = pairs.filter(
      ([q, c, u, v, g]) =>
        (company === "all" || c === Number(company)) &&
        (group === "all" || (group === "different" ? u !== v : group === g)),
    );
    headings = ["question", "company", a, b, "group", "score", "rule"];
    el("left").textContent = left;
    el("right").textContent = right;
    offset = 0;
    page();
    if (location.protocol !== "file:")
      history.replaceState(
        null,
        "",
        "?" + new URLSearchParams({ a, b, score, rule, group, company }),
      );
  }
  function page() {
    const body = el("records").tBodies[0];
    body.replaceChildren();
    for (const [q, c, x, y] of selected.slice(offset, offset + pageSize)) {
      const row = body.insertRow();
      for (const v of [q, c, x ? "Pass" : "Fail", y ? "Pass" : "Fail"])
        row.insertCell().textContent = v;
    }
    el("prev").disabled = offset === 0;
    el("next").disabled = offset + pageSize >= selected.length;
    el("download").disabled = !selected.length;
    el("range").textContent = selected.length
      ? offset + 1 + "–" + Math.min(selected.length, offset + pageSize) + " of " + selected.length
      : "No matching questions";
  }
  el("prev").onclick = () => {
    offset -= pageSize;
    page();
  };
  el("next").onclick = () => {
    offset += pageSize;
    page();
  };
  el("download").onclick = () => {
    const lines = selected.map((row) => [...row, el("score").value, el("rule").value].join(","));
    const link = document.createElement("a");
    link.href = URL.createObjectURL(
      new Blob([[headings.join(","), ...lines].join("\r\n") + "\r\n"], { type: "text/csv" }),
    );
    link.download = "finqa-comparison.csv";
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  };
  function update(group) {
    if (el("a").value === el("b").value) el("b").value = ids.find((id) => id !== el("a").value);
    for (const key of ["a", "b"]) {
      for (const option of el(key).options)
        option.disabled = option.value === el(key === "a" ? "b" : "a").value;
    }
    render(group);
  }
  for (const select of document.querySelectorAll("select"))
    select.onchange = () => update(el("group").value);
  update(params.get("group"));
})();
