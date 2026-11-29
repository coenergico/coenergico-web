/* CoenergiCo — interacciones del sitio (sin dependencias) */
(function () {
  "use strict";
  var KEY = "coenergico-cotizacion";
  var CFG = window.COE || {};

  /* ---------- almacenamiento seguro ---------- */
  function load() {
    try { var v = JSON.parse(localStorage.getItem(KEY) || "[]"); return Array.isArray(v) ? v : []; } catch (e) { return []; }
  }
  function save(list) {
    try { localStorage.setItem(KEY, JSON.stringify(list)); } catch (e) { /* sin almacenamiento: la lista vive solo en esta página */ }
    memory = list; updateCount();
  }
  var memory = load();
  function cart() { return memory; }

  function updateCount() {
    var n = cart().reduce(function (a, i) { return a + (i.qty || 0); }, 0);
    document.querySelectorAll(".cart-count").forEach(function (el) { el.textContent = n; el.setAttribute("data-n", n); });
  }

  function add(item, qty) {
    var list = cart().slice();
    var found = list.find(function (i) { return i.id === item.id; });
    if (found) found.qty += qty; else list.push({ id: item.id, nombre: item.nombre, ref: item.ref || "", img: item.img, url: item.url, qty: qty });
    save(list);
    toast("Agregado a su cotización: " + item.nombre, CFG.root + "cotizacion.html", "Ver cotización");
  }

  function toast(msg, href, label) {
    var old = document.querySelector(".toast"); if (old) old.remove();
    var t = document.createElement("div"); t.className = "toast"; t.setAttribute("role", "status");
    var s = document.createElement("span"); s.textContent = msg; t.appendChild(s);
    if (href) { var a = document.createElement("a"); a.href = href; a.textContent = label; t.appendChild(a); }
    document.body.appendChild(t);
    setTimeout(function () { t.remove(); }, 4200);
  }

  /* ---------- menú móvil ---------- */
  var btn = document.querySelector(".menu-btn"), nav = document.getElementById("nav");
  if (btn && nav) btn.addEventListener("click", function () {
    var open = nav.classList.toggle("open"); btn.setAttribute("aria-expanded", open);
  });

  /* ---------- botones "agregar a cotización" ---------- */
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-add]");
    if (!b) return;
    e.preventDefault();
    var qtyInput = document.getElementById(b.getAttribute("data-qty-input") || "");
    var q = qtyInput ? Math.max(1, parseInt(qtyInput.value, 10) || 1) : 1;
    add(JSON.parse(b.getAttribute("data-add")), q);
  });

  /* ---------- selector de cantidad ---------- */
  document.querySelectorAll(".qty[data-for]").forEach(function (box) {
    var input = box.querySelector("input");
    box.querySelectorAll("button").forEach(function (b) {
      b.addEventListener("click", function () {
        var v = (parseInt(input.value, 10) || 1) + parseInt(b.getAttribute("data-step"), 10);
        input.value = Math.max(1, v);
      });
    });
  });

  /* ---------- galería de ficha ---------- */
  var main = document.getElementById("main-photo");
  document.querySelectorAll(".thumbs button").forEach(function (b) {
    b.addEventListener("click", function () {
      main.src = b.getAttribute("data-src");
      document.querySelectorAll(".thumbs button").forEach(function (x) { x.setAttribute("aria-pressed", x === b); });
    });
  });

  /* ---------- filtros genéricos (catálogo y documentos) ---------- */
  function setupFilter(opts) {
    var items = Array.prototype.slice.call(document.querySelectorAll(opts.items));
    if (!items.length) return;
    var search = document.getElementById(opts.search);
    var buttons = Array.prototype.slice.call(document.querySelectorAll(opts.buttons));
    var info = document.getElementById(opts.info);
    var current = opts.initial || "todas";
    function norm(s) { return (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); }
    function apply() {
      var q = norm(search && search.value), shown = 0;
      items.forEach(function (it) {
        var okCat = current === "todas" || (" " + it.getAttribute(opts.attr) + " ").indexOf(" " + current + " ") > -1;
        var okQ = !q || norm(it.textContent).indexOf(q) > -1;
        it.hidden = !(okCat && okQ); if (!it.hidden) shown++;
      });
      buttons.forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-val") === current); });
      if (info) info.textContent = shown === 0 ? "No hay resultados con ese criterio. Pruebe otra palabra o escríbanos." : shown + (shown === 1 ? opts.one : opts.many);
      try { sessionStorage.setItem(opts.key, current); } catch (e) {}
    }
    buttons.forEach(function (b) { b.addEventListener("click", function () { current = b.getAttribute("data-val"); apply(); }); });
    if (search) search.addEventListener("input", apply);
    var fromHash = (location.hash || "").replace("#", "");
    if (fromHash && buttons.some(function (b) { return b.getAttribute("data-val") === fromHash; })) current = fromHash;
    apply();
  }
  setupFilter({ items: ".pcard[data-cats]", search: "q", buttons: ".chip[data-val]", info: "result-info", attr: "data-cats", one: " producto", many: " productos", key: "coe-cat" });
  setupFilter({ items: ".lote[data-f]", search: "qlote", buttons: ".chip-l[data-val]", info: "lote-info", attr: "data-f", one: " lote", many: " lotes", key: "coe-lote" });
  setupFilter({ items: "tr[data-cat]", search: "qdoc", buttons: ".seg button[data-val]", info: "doc-info", attr: "data-cat", one: " documento", many: " documentos", key: "coe-doc" });

  /* ---------- página de cotización ---------- */
  var qlist = document.getElementById("qlist");
  function renderQuote() {
    if (!qlist) return;
    var list = cart();
    qlist.innerHTML = "";
    if (!list.length) {
      qlist.innerHTML = '<div class="empty"><strong>Su lista de cotización está vacía.</strong><span>Agregue productos desde el catálogo o describa lo que necesita en el formulario.</span><a class="btn btn-primary btn-sm" href="productos.html">Ir al catálogo</a></div>';
      return;
    }
    list.forEach(function (it, idx) {
      var row = document.createElement("div"); row.className = "qitem";
      row.innerHTML = '<img alt="" src="' + it.img + '"><div><div class="name"><a href="' + it.url + '"></a></div><div class="ref"></div></div>' +
        '<div class="qty"><button type="button" aria-label="Menos" data-d="-1">−</button><input type="number" min="1" aria-label="Cantidad"><button type="button" aria-label="Más" data-d="1">+</button></div>' +
        '<button type="button" class="remove">Quitar</button>';
      row.querySelector(".name a").textContent = it.nombre;
      row.querySelector(".ref").textContent = it.ref ? "Ref. " + it.ref : "";
      var inp = row.querySelector("input"); inp.value = it.qty; inp.id = "qty-" + idx;
      inp.addEventListener("change", function () { var l = cart().slice(); l[idx].qty = Math.max(1, parseInt(inp.value, 10) || 1); save(l); renderQuote(); });
      row.querySelectorAll("[data-d]").forEach(function (b) { b.addEventListener("click", function () { var l = cart().slice(); l[idx].qty = Math.max(1, l[idx].qty + parseInt(b.getAttribute("data-d"), 10)); save(l); renderQuote(); }); });
      row.querySelector(".remove").addEventListener("click", function () { var l = cart().slice(); l.splice(idx, 1); save(l); renderQuote(); });
      qlist.appendChild(row);
    });
  }
  renderQuote();

  /* ---------- formularios: arman el mensaje y lo envían por WhatsApp o correo ---------- */
  document.querySelectorAll("form[data-kind]").forEach(function (form) {
    var out = form.parentNode.querySelector(".result");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var ok = true;
      form.querySelectorAll("[required]").forEach(function (f) {
        var err = form.querySelector('[data-err-for="' + f.id + '"]');
        var bad = f.type === "checkbox" ? !f.checked : !f.value.trim() || (f.type === "email" && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.value));
        if (err) err.hidden = !bad;
        if (bad && ok) { f.focus(); ok = false; }
      });
      if (!ok) return;
      var d = new FormData(form), kind = form.getAttribute("data-kind");
      var lines = [kind === "cotizacion" ? "SOLICITUD DE COTIZACIÓN — sitio web CoenergiCo" : kind === "lote" ? "LOTE DE MATERIAL — sitio web CoenergiCo" : "MENSAJE — sitio web CoenergiCo", ""];
      [["tipo", "Quiero"], ["nombre", "Nombre"], ["empresa", "Empresa"], ["nit", "NIT"], ["ciudad", "Ciudad"], ["correo", "Correo"], ["telefono", "Teléfono"], ["asunto", "Asunto"], ["material", "Material"], ["cantidad_lote", "Cantidad"], ["estado_lote", "Estado del material"]].forEach(function (p) {
        var v = (d.get(p[0]) || "").toString().trim(); if (v) lines.push(p[1] + ": " + v);
      });
      if (kind === "cotizacion") {
        var list = cart();
        lines.push("", "Productos:");
        if (list.length) list.forEach(function (i) { lines.push("• " + i.qty + " × " + i.nombre + (i.ref ? " (Ref. " + i.ref + ")" : "")); });
        else lines.push("• (sin productos del catálogo; ver comentarios)");
      }
      var msg = (d.get("mensaje") || "").toString().trim();
      if (msg) lines.push("", "Comentarios:", msg);
      var text = lines.join("\n");
      var to = form.getAttribute("data-to") || CFG.ventas;
      var subject = kind === "lote" ? "Lote de material — " + (d.get("tipo") || "") + " — " + (d.get("material") || "") : kind === "cotizacion" ? "Solicitud de cotización — " + (d.get("empresa") || d.get("nombre")) : "Contacto web — " + (d.get("asunto") || d.get("nombre"));
      out.hidden = false;
      out.querySelector("pre").textContent = text;
      out.querySelector(".wa-send").href = "https://wa.me/" + CFG.whatsapp + "?text=" + encodeURIComponent(text);
      out.querySelector(".mail-send").href = "mailto:" + to + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(text);
      out.querySelector(".mail-to").textContent = to;
      out.scrollIntoView({ behavior: "smooth", block: "nearest" });
    });
  });
  document.addEventListener("click", function (e) {
    var b = e.target.closest(".copy-msg"); if (!b) return;
    var pre = b.closest(".result").querySelector("pre");
    function sel() { var r = document.createRange(); r.selectNodeContents(pre); var s = getSelection(); s.removeAllRanges(); s.addRange(r); }
    try {
      navigator.clipboard.writeText(pre.textContent).then(function () { toast("Solicitud copiada."); }, function () { sel(); toast("Texto seleccionado: cópielo con Ctrl+C."); });
    } catch (err) { sel(); toast("Texto seleccionado: cópielo con Ctrl+C."); }
  });

  updateCount();
})();
