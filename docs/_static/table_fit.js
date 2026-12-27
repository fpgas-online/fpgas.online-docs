// SPDX-License-Identifier: Apache-2.0
// A table that is wider than the page because of its whole code (a command, a key, a path: code that must
// not break) is marked "squeezed", and so are its long codes (long-whole, docs/_ext/table_code.py), one at a
// time, the widest first, until the table fits. A squeezed code scrolls in a box of its own
// (docs/_static/custom.css, "Tables"); every other code keeps its whole width. Only when that makes the table
// fit: otherwise the table keeps its code whole and scrolls sideways in its own box as before.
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
      const codes = [...table.querySelectorAll("code.long-whole")];
      if (!codes.length) continue;
      const unsqueeze = () => [table, ...codes].forEach((part) => part.classList.remove(SQUEEZED));
      unsqueeze();  // from scratch each time: after a change of width, or a font that loaded late
      if (table.scrollWidth <= table.clientWidth) continue;
      // the widest first, each measured whole; stop as soon as the table fits, so the rest keep their width
      const widest = codes.map((code) => [code.getBoundingClientRect().width, code]).sort((a, b) => b[0] - a[0]);
      table.classList.add(SQUEEZED);
      let fits = false;
      for (const [, code] of widest) {
        code.classList.add(SQUEEZED);
        fits = table.scrollWidth <= table.clientWidth;
        if (fits) break;
      }
      if (!fits) unsqueeze();
    }
    keyboard();
  }

  let pending = 0;
  function later() {
    cancelAnimationFrame(pending);
    pending = requestAnimationFrame(fit);
  }

  function start() {
    document.querySelectorAll("article[role=main] table.docutils").forEach(roles);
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
