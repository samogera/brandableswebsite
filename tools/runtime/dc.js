/* Brandables page runtime: renders a page template from state, pre-rendered on the server and hydrated in the browser. */
(function (root) {
  'use strict';
  var SVG_NS = 'http://www.w3.org/2000/svg';
  var SVG_ATTR = { viewbox: 'viewBox', preserveaspectratio: 'preserveAspectRatio', gradientunits: 'gradientUnits', gradienttransform: 'gradientTransform', patternunits: 'patternUnits', stddeviation: 'stdDeviation', textlength: 'textLength', markerwidth: 'markerWidth', markerheight: 'markerHeight', refx: 'refX', refy: 'refY', pathlength: 'pathLength' };
  var SVG_TAG = { lineargradient: 'linearGradient', radialgradient: 'radialGradient', clippath: 'clipPath', textpath: 'textPath', feGaussianBlur: 'feGaussianBlur' };
  var VOID = { area: 1, base: 1, br: 1, col: 1, embed: 1, hr: 1, img: 1, input: 1, link: 1, meta: 1, source: 1, track: 1, wbr: 1 };
  var EVT = { onclick: 'click', oninput: 'input', onchange: 'change', onsubmit: 'submit', onkeydown: 'keydown', onfocus: 'focus', onblur: 'blur' };

  function DCLogic(props) { this.props = props || {}; this.state = {}; }
  DCLogic.prototype.setState = function (patch) {
    if (typeof patch === 'function') patch = patch(this.state);
    this.state = Object.assign({}, this.state, patch);
    if (this.__schedule) this.__schedule();
  };

  var HOLE = /\{\{\s*([^}]*?)\s*\}\}/g;
  function lookup(path, scopes) {
    if (path === 'true') return true; if (path === 'false') return false;
    var parts = path.split('.');
    for (var i = scopes.length - 1; i >= 0; i--) {
      var s = scopes[i];
      if (s && Object.prototype.hasOwnProperty.call(s, parts[0])) {
        var v = s[parts[0]];
        for (var j = 1; j < parts.length; j++) { if (v == null) return undefined; v = v[parts[j]]; }
        return v;
      }
    }
    return undefined;
  }
  function single(str) { var m = /^\s*\{\{\s*([^}]*?)\s*\}\}\s*$/.exec(str); return m ? m[1] : null; }
  function interp(str, scopes) {
    if (str.indexOf('{{') < 0) return str;
    return str.replace(HOLE, function (_, p) { var v = lookup(p, scopes); return v == null || v === false ? (v === false ? 'false' : '') : String(v); });
  }

  /* template node: string | [tag, attrs, children] ; vnode: {t:'#'} text | {tag, a, e, c, ns, opaque} */
  function build(nodes, scopes, ns, out) {
    for (var i = 0; i < nodes.length; i++) {
      var n = nodes[i];
      if (typeof n === 'string') { out.push({ t: interp(n, scopes) }); continue; }
      var tag = n[0], attrs = n[1], kids = n[2];
      if (tag === 'sc-for') {
        var list = lookup(single(attrs.list) || '', scopes) || [];
        var as = attrs.as || 'item';
        for (var k = 0; k < list.length; k++) { var sc = {}; sc[as] = list[k]; if (attrs.index) sc[attrs.index] = k; build(kids, scopes.concat([sc]), ns, out); }
        continue;
      }
      if (tag === 'sc-if') {
        var v = lookup(single(attrs.value) || '', scopes);
        if (v) build(kids, scopes, ns, out);
        continue;
      }
      if (tag === 'dc-import') { out.push({ tag: 'div', a: { 'data-dc-import': attrs.name, style: 'display:contents' }, e: {}, c: [], opaque: attrs.name }); continue; }
      var cns = ns || (tag === 'svg' ? SVG_NS : null);
      var a = {}, e = {};
      for (var key in attrs) {
        if (key.indexOf('hint-') === 0) continue;
        var val = attrs[key];
        if (EVT[key]) { var fn = lookup(single(val) || '', scopes); if (typeof fn === 'function') e[EVT[key]] = fn; continue; }
        var sp = single(val);
        if (sp !== null) { var hv = lookup(sp, scopes); if (hv == null) continue; a[key] = String(hv); }
        else a[key] = interp(val, scopes);
      }
      if (e.change && (tag === 'textarea' || (tag === 'input' && !/^(checkbox|radio|file|range)$/.test(a.type || '')))) { if (!e.input) e.input = e.change; delete e.change; }
      var c = [];
      build(kids, scopes, cns, c);
      out.push({ tag: tag, a: a, e: e, c: c, ns: cns });
    }
    return out;
  }

  /* ---------- server render ---------- */
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function escA(s) { return String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;'); }
  function toHTML(vnodes, rawParent, imports) {
    var h = '';
    for (var i = 0; i < vnodes.length; i++) {
      var v = vnodes[i];
      if (v.t !== undefined) { h += rawParent ? v.t : esc(v.t); continue; }
      var tag = v.ns ? (SVG_TAG[v.tag] || v.tag) : v.tag;
      h += '<' + tag;
      for (var k in v.a) h += ' ' + (v.ns ? (SVG_ATTR[k] || k) : k) + (v.a[k] === '' && !v.ns ? '' : '="' + escA(v.a[k]) + '"');
      h += '>';
      if (VOID[tag] && !v.ns) continue;
      if (v.opaque && imports && imports[v.opaque]) h += imports[v.opaque];
      else h += toHTML(v.c, tag === 'style' || tag === 'script', imports);
      h += '</' + tag + '>';
    }
    return h;
  }

  /* ---------- client patch ---------- */
  function setAttrs(el, v) {
    var prev = el.__a || {};
    for (var k in prev) if (!(k in v.a)) { el.removeAttribute(v.ns ? (SVG_ATTR[k] || k) : k); }
    for (var k2 in v.a) {
      var name = v.ns ? (SVG_ATTR[k2] || k2) : k2, val = v.a[k2];
      if (k2 === 'value' && (v.tag === 'input' || v.tag === 'textarea' || v.tag === 'select')) { if (el.value !== val) el.value = val; continue; }
      if (k2 === 'checked' && v.tag === 'input') { el.checked = true; }
      if (el.getAttribute(name) !== val) el.setAttribute(name, val);
    }
    el.__a = v.a;
    el.__h = v.e;
    for (var ev in v.e) if (!el['__l' + ev]) { el['__l' + ev] = true; el.addEventListener(ev, handler); }
  }
  function handler(e) { var h = this.__h && this.__h[e.type]; if (h) h(e); }
  function create(v) {
    if (v.t !== undefined) return document.createTextNode(v.t);
    var el = v.ns ? document.createElementNS(SVG_NS, SVG_TAG[v.tag] || v.tag) : document.createElement(v.tag);
    setAttrs(el, v);
    if (!v.opaque) for (var i = 0; i < v.c.length; i++) el.appendChild(create(v.c[i]));
    if (v.tag === 'textarea') el.value = textOf(v.c);
    return el;
  }
  function textOf(c) { var s = ''; for (var i = 0; i < c.length; i++) if (c[i].t !== undefined) s += c[i].t; return s; }
  function same(node, v) {
    if (v.t !== undefined) return node.nodeType === 3;
    if (node.nodeType !== 1) return false;
    var name = node.localName || node.nodeName.toLowerCase();
    return name.toLowerCase() === (SVG_TAG[v.tag] || v.tag).toLowerCase();
  }
  function patch(parent, vnodes) {
    var kids = parent.childNodes, i = 0;
    // drop comments
    for (var x = kids.length - 1; x >= 0; x--) if (kids[x].nodeType === 8) parent.removeChild(kids[x]);
    for (; i < vnodes.length; i++) {
      var v = vnodes[i], node = kids[i];
      if (!node) { parent.appendChild(create(v)); continue; }
      if (!same(node, v)) { parent.replaceChild(create(v), node); continue; }
      if (v.t !== undefined) { if (node.data !== v.t) node.data = v.t; continue; }
      setAttrs(node, v);
      if (v.opaque) continue;
      if (v.tag === 'textarea') { var tv = textOf(v.c); if (node.value !== tv && document.activeElement !== node) node.value = tv; continue; }
      if (v.tag === 'style' || v.tag === 'script') { var raw = textOf(v.c); if (node.textContent !== raw) node.textContent = raw; continue; }
      patch(node, v.c);
    }
    while (kids.length > vnodes.length) parent.removeChild(kids[kids.length - 1]);
  }

  function instantiate(Comp, props) {
    var inst = new Comp(props || {});
    if (!inst.state) inst.state = {};
    return inst;
  }

  function mount(el, tpl, Comp, imports) {
    var inst = instantiate(Comp);
    var pending = false;
    function render() {
      pending = false;
      var vals = inst.renderVals ? inst.renderVals() : {};
      patch(el, build(tpl, [vals], null, []));
    }
    inst.__schedule = function () { if (!pending) { pending = true; (window.queueMicrotask || setTimeout)(render); } };
    render();
    if (imports) {
      var slots = el.querySelectorAll('[data-dc-import]');
      for (var s = 0; s < slots.length; s++) { var def = imports[slots[s].getAttribute('data-dc-import')]; if (def) mount(slots[s], def.tpl, def.Comp); }
    }
    if (inst.componentDidMount) inst.componentDidMount();
    return inst;
  }

  function ssr(tpl, Comp, imports) {
    var inst = instantiate(Comp);
    var vals = inst.renderVals ? inst.renderVals() : {};
    return toHTML(build(tpl, [vals], null, []), false, imports);
  }

  var api = { DCLogic: DCLogic, mount: mount, ssr: ssr };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.DC = api;
})(typeof window !== 'undefined' ? window : this);
