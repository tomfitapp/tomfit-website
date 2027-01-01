/* TOMfit Info-Bank – one page: sorts the articles into NEW / subject panels.
   No tracking, no cookies. NEW = articles marked isNew: true (until Tomek removes the mark);
   every other article stays in its subject panel, newest first. */
(function () {
  'use strict';
  var MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var GROUPS = ['health', 'exercises', 'supplements'];

  function parse(s) { var p = s.split('-'); return new Date(+p[0], +p[1] - 1, +p[2]); }
  function label(s) { var d = parse(s); return MONTHS[d.getMonth()] + ' ' + d.getFullYear(); }
  function newestFirst(list) {
    return list.map(function (a, i) { return { a: a, i: i }; })
      .sort(function (x, y) { var d = parse(y.a.added) - parse(x.a.added); return d || x.i - y.i; })
      .map(function (o) { return o.a; });
  }

  function sortArticles(articles) {
    var out = { 'new': newestFirst(articles.filter(function (a) { return a.isNew; })) };
    GROUPS.forEach(function (g) {
      out[g] = newestFirst(articles.filter(function (a) { return !a.isNew && a.group === g; }));
    });
    return out;
  }

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }
  function pdfLink(a) {
    var l = el('a', '', 'Free PDF – open now');
    l.href = a.pdf; l.target = '_blank'; l.rel = 'noopener';
    return l;
  }

  function renderPanels(root, sorted) {
    ['new'].concat(GROUPS).forEach(function (g) {
      var box = root.querySelector('[data-g="' + g + '"] [data-list]');
      if (!box) return;
      box.textContent = '';
      var list = sorted[g];
      if (!list.length) {
        box.appendChild(el('p', 'ibempty', g === 'new' ? 'No new articles right now. Fresh guides appear here for 2 weeks.' : 'No articles here yet.'));
        return;
      }
      list.forEach(function (a) {
        var e = el('div', 'ibe');
        e.appendChild(el('b', '', a.title));
        e.appendChild(el('span', 's', a.sub));
        e.appendChild(el('span', 'd', label(a.added)));
        e.appendChild(pdfLink(a));
        box.appendChild(e);
      });
    });
  }

  window.TOMFIT_IB = { sort: sortArticles };

  var data = window.TOMFIT_ARTICLES;
  if (!data) return;
  var panels = document.querySelector('[data-ib-panels]');
  if (panels) renderPanels(panels, sortArticles(data));
})();
