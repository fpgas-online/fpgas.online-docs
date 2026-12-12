// SPDX-License-Identifier: Apache-2.0
// A table that is wider than the page because of its whole code (a command, a key, a path: code that must
// not break) is marked "squeezed", and its long code (long-whole, docs/_ext/table_code.py) then scrolls in a
// box of its own (docs/_static/custom.css, "Tables"), so that the table's words fit the page. Only when that
// makes the table fit: otherwise the table keeps its code whole and scrolls sideways in its own box as before.
// A table that fits the page is never touched. Without this script every table keeps its code whole.
(() => {
  "use strict";
  const SQUEEZED = "squeezed";

  function fit() {
    for (const table of document.querySelectorAll("article[role=main] table.docutils:not(.nowrap)")) {
      if (!table.querySelector("code.long-whole")) continue;
      table.classList.remove(SQUEEZED);
      if (table.scrollWidth <= table.clientWidth) continue;
      table.classList.add(SQUEEZED);
      if (table.scrollWidth > table.clientWidth) table.classList.remove(SQUEEZED);
    }
  }

  let pending = 0;
  function later() {
    cancelAnimationFrame(pending);
    pending = requestAnimationFrame(fit);
  }

  function start() {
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
