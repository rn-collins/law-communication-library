// State map: tapping a tile shows that state's status, its official source and the articles that cover it.
// Without JavaScript each tile is a link to the same entry in "Every state, in words".
(function () {
  // Index: sections start folded. Open them on wide screens, and whenever a search or filter is active.
  var folds = [].slice.call(document.querySelectorAll('.sec-fold'));
  var q = document.getElementById('q'), sf = document.getElementById('section-filter');
  var wide = window.matchMedia('(min-width: 761px)');
  function setFolds() { var on = wide.matches || !!((q && q.value.trim()) || (sf && sf.value)); folds.forEach(function (d) { d.open = on; }); }
  if (folds.length) { if (q) q.addEventListener('input', setFolds); if (sf) sf.addEventListener('change', setFolds); setFolds(); }
  function openTarget() { var t = location.hash && document.getElementById(location.hash.slice(1)); var d = t && t.closest('details'); if (d) d.open = true; }
  window.addEventListener('hashchange', openTarget); openTarget();
  var el = document.getElementById('state-data');
  var panel = document.getElementById('state-panel');
  if (!el || !panel) return;
  var data = JSON.parse(el.textContent);
  function esc(t) { var d = document.createElement('div'); d.textContent = t; return d.innerHTML; }
  function show(code, tile) {
    var s = data.states[code]; if (!s) return;
    var h = '<h3>' + esc(s.name) + '</h3><span class="tag t-' + s.status + '">' + esc(data.labels[s.status]) + '</span>';
    if (s.text) {
      h += '<p>' + esc(s.text) + '</p><p class="src">Official source: ' + s.sources.map(function (x) {
        return '<a href="' + esc(x.url) + '" target="_blank" rel="noopener">' + esc(x.name) + '</a>';
      }).join(' · ') + '</p>' +
        '<p class="fed-here"><strong>Federal law still lists psilocybin in Schedule I here.</strong> <a href="' + esc(data.fed.url) + '" target="_blank" rel="noopener">' + esc(data.fed.name) + '</a></p>';
    } else {
      h += '<p>We have not yet checked ' + esc(s.name) + '&#39;s own law against official sources. Federal law lists psilocybin in Schedule I here, as everywhere.</p>' +
        '<p class="src">Federal source: <a href="' + esc(data.fed.url) + '" target="_blank" rel="noopener">' + esc(data.fed.name) + '</a></p>';
    }
    if (s.arts.length) {
      h += '<p class="src">' + (s.total > s.arts.length ? 'Top ' + s.arts.length + ' of ' + s.total + ' articles that mention it' : 'Articles that mention it') + ':</p><ul>' +
        s.arts.map(function (a) { return '<li><a href="/articles/' + a.s + '">' + esc(a.t) + '</a></li>'; }).join('') + '</ul>';
    } else {
      h += '<p class="src">No article yet.</p>';
    }
    panel.innerHTML = h;
    panel.classList.remove('flash'); void panel.offsetWidth; panel.classList.add('flash');
    document.querySelectorAll('.tile[aria-current]').forEach(function (t) { t.removeAttribute('aria-current'); });
    if (tile) tile.setAttribute('aria-current', 'true');
  }
  document.querySelectorAll('.tile').forEach(function (t) {
    t.addEventListener('click', function (e) {
      e.preventDefault();
      show(t.dataset.st, t);
      // shareable state: the URL now opens this state's panel
      history.replaceState(null, '', '#map-' + t.dataset.st);
      if (window.matchMedia('(max-width: 900px)').matches) panel.scrollIntoView({ block: 'start', behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    });
  });
  // open the panel for a shared link like /#st-OR
  var m = /^#map-([A-Z]{2})$/.exec(location.hash);
  if (m && data.states[m[1]]) {
    var tile = document.querySelector('.tile[data-st="' + m[1] + '"]');
    show(m[1], tile);
    document.getElementById('map').scrollIntoView();
  }
})();
