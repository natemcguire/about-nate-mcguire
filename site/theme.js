// Carries the page's colours from one page of the site to the next. The home
// page saves the pair it is showing; every page that loads this file, before
// its first paint, picks the pair up again. It lasts as long as the tab does.
(function () {
  try {
    var pair = /^(#[0-9a-f]{6}) (#[0-9a-f]{6})$/i.exec(window.sessionStorage.getItem("colours") || "");
    if (!pair) return;
    var root = document.documentElement;
    root.style.setProperty("--paper", pair[1]);
    root.style.setProperty("--ink", pair[2]);
    var bar = document.querySelector('meta[name="theme-color"]');
    if (bar) bar.setAttribute("content", pair[1]);
  } catch (error) {
    // no storage: the page keeps its first colours
  }
})();
