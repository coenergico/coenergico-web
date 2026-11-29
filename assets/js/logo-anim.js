/* CoenergiCo: puntos dorados que recorren los cables del logo (un solo sentido).
   Se aplica a todo <svg class="logo-anim" data-logo="ruta-al-png">. Sin JS, o con «reducir movimiento», el logo queda quieto. */
(function () {
  "use strict";
  var PATHS = ["M49,4 L26.2,45.2 L12.8,69.8 L10.2,75.8 L7,86 L5.6,92.4 L5,98.2 L5,110 L6,119.2 L7.6,125 L9.6,129.6 L12.8,134.8 L16,138.8 L20.2,142.6 L27.2,147.2 L32.2,149.2 L41,151.2 L50,152 L157.8,152 L166.2,151 L177.2,150.8 L194,152 L322.4,152 L327.8,151.4 L331.6,151.6 L342.6,151.2 L356,152 L478.4,152 L483.8,151.4 L495,151.2 L506,152 L581,152 L588.2,151.2 L593.3,150.8", "M67.7,4.7 L55.8,26 L51.8,33.2 L49.2,38.8 L43.6,48.6 L39.2,55.2 L30.6,70.8 L27,79.4 L24.4,88 L23.4,93.8 L23.2,100.2 L23.6,106 L25.4,114.2 L29,123.4 L32,127.8 L36.4,131.6 L45.4,136.4 L50.2,138 L58.2,139 L165.6,139 L173.8,138.4 L184.8,138.4 L199,139 L330.4,139 L335.6,138.6 L339.4,138.8 L347,138.4 L353.8,138.8 L486.4,139 L502.6,138 L517,139 L593.8,139 L597.7,138.7", "M80.7,4.7 L71.6,21.4 L64.8,33.2 L62.2,38.8 L56.8,48.6 L45.6,68.8 L42,76.6 L40,82.4 L38.6,88.8 L38,95.2 L38.2,101 L39.6,109 L41.6,113.4 L44.4,117.2 L49.6,121.8 L56.2,125 L62,126.4 L68,127 L172.6,127 L202.8,126.8 L338,127 L352.6,126.4 L363,126.6 L493.8,127 L499,126.8 L506,127 L509.8,126.8 L516.6,127 L598.6,127 L603,126.7", "M93.3,5.3 L79.4,31 L75.6,38.6 L66.6,53.8 L57.4,71.8 L53.4,80.8 L51.6,86.6 L51,95 L52,101.4 L54.2,106.6 L55.4,108.4 L59.6,111.2 L64.8,113.4 L68.2,114.4 L74,115 L181.2,115 L194.6,115.4 L343.8,115 L355.4,115.2 L371.2,114.6 L432.8,115 L449,116 L465.2,115 L499.6,115 L515,115.2 L604.8,115 L609.7,114.7", "M106.7,4.7 L92.2,31.4 L84.8,45.6 L78.2,57.2 L68.2,76.6 L65.6,82.4 L63.8,89 L63.4,97.8 L64.7,101.7"];
  var SPEED = 1, COUNT = 2, V = 0.11; /* velocidad normal, 2 puntos por cable */
  if (window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var NS = "http://www.w3.org/2000/svg", uid = 0;
  function el(n, a, p) { var e = document.createElementNS(NS, n); for (var k in a) e.setAttribute(k, a[k]); if (p) p.appendChild(e); return e; }
  var logos = [].map.call(document.querySelectorAll("svg.logo-anim[data-logo]"), function (svg) {
    var src = svg.getAttribute("data-logo"), id = "coe-logo-" + (uid++);
    var defs = el("defs", {}, svg);
    svg.insertBefore(defs, svg.firstChild);
    var mask = el("mask", { id: id, maskUnits: "userSpaceOnUse", x: 0, y: 0, width: 628, height: 182 }, defs);
    el("image", { href: src, width: 628, height: 182 }, mask);
    var g = el("radialGradient", { id: id + "g" }, defs);
    [["0", "#fffbe8", 1], [".3", "#ffe27a", 1], [".7", "#d4a017", 1], ["1", "#b8860b", 0]].forEach(function (s) { el("stop", { offset: s[0], "stop-color": s[1], "stop-opacity": s[2] }, g); });
    var h = el("radialGradient", { id: id + "h" }, defs);
    [["0", "#ffd84d", .85], [".4", "#e6b422", .35], ["1", "#e6b422", 0]].forEach(function (s) { el("stop", { offset: s[0], "stop-color": s[1], "stop-opacity": s[2] }, h); });
    var halo = el("g", {}, svg), core = el("g", { mask: "url(#" + id + ")" }, svg);
    var paths = PATHS.map(function (d) { return el("path", { d: d, fill: "none", stroke: "none" }, defs); });
    var L = { svg: svg, paths: paths, lens: paths.map(function (p) { return p.getTotalLength(); }), dots: [], visible: true };
    paths.forEach(function (p, i) {
      var n = i === 4 ? 1 : COUNT;
      for (var k = 0; k < n; k++) {
        var trail = [];
        for (var t = 0; t < 18; t++) trail.push(el("circle", { r: (t === 0 ? 8 : 7 - t * 0.28), fill: "url(#" + id + "g)", opacity: (0.9 - t / 20).toFixed(2), visibility: "hidden" }, core));
        L.dots.push({ i: i, phase: (k / n) + i * 0.137, trail: trail, halo: el("circle", { r: 18, fill: "url(#" + id + "h)", visibility: "hidden" }, halo) });
      }
    });
    if ("IntersectionObserver" in window) new IntersectionObserver(function (en) { L.visible = en[0].isIntersecting; }).observe(svg);
    return L;
  });
  if (!logos.length) return;
  var last = performance.now(), clock = 0;
  function frame(now) {
    var dt = Math.min(64, now - last); last = now; clock += dt * SPEED;
    logos.forEach(function (L) {
      if (!L.visible) return;
      L.dots.forEach(function (D) {
        var len = L.lens[D.i], cyc = len + 120, s = (clock * V + D.phase * cyc) % cyc, on = s < len;
        D.trail.forEach(function (c, t) {
          var ss = s - t * 2.6;
          if (!on || ss < 0) { c.setAttribute("visibility", "hidden"); return; }
          var q = L.paths[D.i].getPointAtLength(ss);
          c.setAttribute("visibility", "visible"); c.setAttribute("cx", q.x); c.setAttribute("cy", q.y);
        });
        if (on) {
          var q = L.paths[D.i].getPointAtLength(s);
          D.halo.setAttribute("visibility", "visible"); D.halo.setAttribute("cx", q.x); D.halo.setAttribute("cy", q.y);
          D.halo.setAttribute("opacity", Math.max(0, Math.min(1, s / 30, (len - s) / 30)).toFixed(2));
        } else D.halo.setAttribute("visibility", "hidden");
      });
    });
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
