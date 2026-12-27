// Every value from the server is added as text, never as HTML.
function el(tag, className, ...children) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  node.append(...children);
  return node;
}

function rawJson(title, data, open) {
  const details = el("details", "", el("summary", "", title), el("pre", "", JSON.stringify(data, null, 2)));
  details.open = open;
  return details;
}

async function request(path, body) {
  const options = body && {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  };
  const response = await fetch(path, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(typeof data.detail === "string" ? data.detail : "The request failed. Try again.");
  }
  return data;
}

// Tabs
const tabs = [...document.querySelectorAll('[role="tab"]')];
function selectTab(tab) {
  for (const other of tabs) {
    const selected = other === tab;
    other.setAttribute("aria-selected", selected);
    other.tabIndex = selected ? 0 : -1;
    document.getElementById(other.getAttribute("aria-controls")).hidden = !selected;
  }
}
tabs.forEach((tab, index) => {
  tab.addEventListener("click", () => selectTab(tab));
  tab.addEventListener("keydown", (event) => {
    if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
    const next = tabs[(index + 1) % tabs.length];
    selectTab(next);
    next.focus();
  });
});

// Both tabs share the same form behavior.
function setUpForm(section, submit) {
  const form = section.querySelector("form");
  const textarea = form.querySelector("textarea");
  const button = form.querySelector(".primary");
  const error = form.querySelector(".error");
  const label = button.textContent;

  form.querySelectorAll(".examples button").forEach((example) =>
    example.addEventListener("click", () => {
      textarea.value = example.textContent;
      textarea.focus();
    }));

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    error.textContent = "";
    button.disabled = true;
    button.textContent = "Working…";
    try {
      section.querySelector(".result").replaceChildren(...(await submit(textarea.value)));
    } catch (problem) {
      error.textContent = problem.message;
    } finally {
      button.disabled = false;
      button.textContent = label;
    }
  });
}

// Task 1
const complaintSection = document.getElementById("complaint");

async function loadRecords() {
  const records = await request("/api/complaints");
  const rows = records.map((record) => el("tr", "",
    el("td", "", record.id),
    el("td", "", record.complaint),
    el("td", "", record.category),
    el("td", record.priority, record.priority),
    el("td", "", record.classified_by === "rules" ? "Keyword rules" : record.classified_by),
    el("td", "", new Date(record.created_at).toLocaleString([], { dateStyle: "medium", timeStyle: "short" })),
  ));
  if (!rows.length) {
    const cell = el("td", "empty", "No complaints saved yet.");
    cell.colSpan = 6;
    rows.push(el("tr", "", cell));
  }
  complaintSection.querySelector("tbody").replaceChildren(...rows);
}

setUpForm(complaintSection, async (complaint) => {
  const record = await request("/api/complaints", { complaint });
  await loadRecords();
  return [
    el("dl", "verdict",
      el("div", "", el("dt", "", "Category"), el("dd", "", record.category)),
      el("div", "", el("dt", "", "Priority"), el("dd", record.priority, record.priority))),
    el("div", "step", el("p", "", record.reason)),
    rawJson("JSON output", record, true),
  ];
});
loadRecords().catch(() => {});

// Task 5
setUpForm(document.getElementById("tools"), async (query) => {
  const { response, log } = await request("/api/tools", { query });
  const decision = response.tool_calls.length
    ? `Call ${response.tool_calls.map((call) => call.tool_name).join(", then ")}`
    : "Answer without calling a tool";
  return [
    el("div", "step", el("h3", "", "Answer"), el("p", "answer", response.answer)),
    el("div", "step", el("h3", "", "Model's decision"), el("p", "", decision)),
    ...response.tool_calls.map((call) => el("div", "tool",
      el("h3", "", `${call.tool_name}(${JSON.stringify(call.arguments)})`),
      call.status === "success"
        ? el("p", "", `Arguments passed validation. Result: ${JSON.stringify(call.result)}`)
        : el("p", "rejected", `Rejected, not run. ${call.error}`))),
    rawJson("Execution log", log, false),
  ];
});
