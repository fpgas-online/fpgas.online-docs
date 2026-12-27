// SPDX-License-Identifier: Apache-2.0
// A table that is wider than the page because of its whole code (a command, a key, a path: code that must
// not break) is marked "squeezed", and its long code (long-whole, docs/_ext/table_code.py) then scrolls in a
// box of its own (docs/_static/custom.css, "Tables"), so that the table's words fit the page. Only when that
// makes the table fit: otherwise the table keeps its code whole and scrolls sideways in its own box as before.
// A table that fits the page is never touched. Without this script every table keeps its code whole.
// Long code with a slash and no space (a path, an address) breaks after its slashes instead of scrolling.
//
// The style sheet shows tables and their parts as blocks, and some browsers then tell a screen reader of no
// table at all: the roles are given back here. What scrolls sideways can be reached with the Tab key.
(() => {
  "use strict";
  const SQUEEZED = "squeezed";

  const ROLES = { TABLE: "table", THEAD: "rowgroup", TBODY: "rowgroup", TR: "row", TH: "columnheader", TD: "cell" };

  function roles(table) {
    for (const part of [table, ...table.querySelectorAll("thead, tbody, tr, th, td")]) {
      if (part.closest("table") !== table || part.hasAttribute("role")) continue;
      part.setAttribute("role", part.tagName === "TH" && part.closest("tbody") ? "rowheader" : ROLES[part.tagName]);
    }
  }

  // <code>a/b/c</code>: each part in a span of its own, with a place to break after its slash
  function splitPath(code) {
    const text = code.textContent;
    if (!/\/./.test(text) || /\s/.test(text)) return;
    code.classList.add("path");
    code.replaceChildren(...(text.match(/[^/]*\/+|[^/]+$/g)).flatMap((words) => {
      const part = document.createElement("span");
      part.className = "part";
      part.textContent = words;
      return [part, document.createElement("wbr")];
    }));
  }

  // the Tab key stops at what scrolls sideways, and at nothing else
  function reachable(box) {
    const scrolls = box.scrollWidth > box.clientWidth + 1 && /auto|scroll/.test(getComputedStyle(box).overflowX);
    if (scrolls) box.tabIndex = 0;
    else box.removeAttribute("tabindex");
  }

  function keyboard() {
    for (const table of document.querySelectorAll("article[role=main] table.docutils")) {
      reachable(table);
      table.querySelectorAll("td code").forEach(reachable);
    }
  }

  function fit() {
    for (const table of document.querySelectorAll("article[role=main] table.docutils:not(.nowrap)")) {
      if (!table.querySelector("code.long-whole")) continue;
      table.classList.remove(SQUEEZED);
      if (table.scrollWidth <= table.clientWidth) continue;
      table.classList.add(SQUEEZED);
      if (table.scrollWidth > table.clientWidth) table.classList.remove(SQUEEZED);
    }
    keyboard();
  }

  let pending = 0;
  function later() {
    cancelAnimationFrame(pending);
    pending = requestAnimationFrame(fit);
  }

  // every body cell carries its column's header, shown above it when the table is stacked; a table whose rows do
  // not line up with its header (a span, a missing header) gets none
  function label(table) {
    const heads = [...table.querySelectorAll(":scope > thead > tr:last-child > th")].map((h) => h.textContent.trim());
    const rows = [...table.querySelectorAll(":scope > tbody > tr")];
    if (!heads.length || heads.some((h) => !h)) return;
    if (rows.some((r) => r.children.length !== heads.length || [...r.children].some((c) => c.colSpan > 1))) return;
    rows.forEach((r) => [...r.children].forEach((c, i) => c.setAttribute("data-label", heads[i])));
    table.classList.add("labelled");
  }

  function start() {
    document.querySelectorAll("article[role=main] table.docutils").forEach(roles);
    document.querySelectorAll("article[role=main] table.docutils").forEach(label);
    document.querySelectorAll("article[role=main] table.docutils:not(.nowrap) code.long-whole").forEach(splitPath);
    fit();
    const main = document.querySelector("article[role=main]");
    if (main && "ResizeObserver" in window) {
      // only a change of width: squeezing a table changes the page's height
      let width = main.clientWidth;
      new ResizeObserver(() => {
        if (main.clientWidth !== width) {
          width = main.clientWidth;
          later();
        }
      }).observe(main);
    } else {
      window.addEventListener("resize", later);
    }
    if (document.fonts) document.fonts.ready.then(later);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
