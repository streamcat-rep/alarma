(function () {
  var form = document.querySelector('.filtros');
  var botones = form.querySelectorAll('button[data-filtro]');
  var estado = document.querySelector('.estado');
  var nota = document.querySelector('.nota');
  var vacio = document.querySelector('.vacio');
  var saltos = {};
  var filtro = '';

  // Sin tildes ni mayúsculas: «espana» encuentra «España».
  function llano(s) {
    return s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  }
  document.querySelectorAll('.indice a').forEach(function (a) {
    saltos[a.getAttribute('href').slice(1)] = a.parentNode;
  });
  var anos = Array.from(document.querySelectorAll('.ano')).map(function (s) {
    return {
      nodo: s,
      cuenta: s.querySelector('h2 small'),
      salto: saltos[s.id],
      meses: Array.from(s.querySelectorAll('.mes')).map(function (m) {
        return {
          nodo: m,
          filas: Array.from(m.querySelectorAll('li')).map(function (li) {
            var d = li.dataset;
            return { nodo: li, munis: d.munis === '1', serie: d.serie, texto: llano(li.textContent + ' ' + d.resumen + ' ' + s.id.slice(1)) };
          })
        };
      })
    };
  });
  function plural(n) { return n + (n === 1 ? ' artículo' : ' artículos'); }

  function aplicar(guardar) {
    var serie = form.serie.value;
    var palabras = llano(form.q.value).split(/\s+/).filter(Boolean);
    var total = 0;
    anos.forEach(function (a) {
      var na = 0;
      a.meses.forEach(function (m) {
        var nm = 0;
        m.filas.forEach(function (f) {
          var ok = (!filtro || f.munis) && (!serie || f.serie === serie) &&
            palabras.every(function (p) { return f.texto.indexOf(p) !== -1; });
          f.nodo.hidden = !ok;
          if (ok) nm++;
        });
        m.nodo.hidden = !nm;
        na += nm;
      });
      a.nodo.hidden = a.salto.hidden = !na;
      a.cuenta.textContent = plural(na);
      total += na;
    });
    botones.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.filtro === filtro)); });
    estado.textContent = plural(total) + (filtro ? ' de Munis' : '');
    nota.hidden = !filtro;
    vacio.hidden = total > 0;
    if (guardar) {
      var p = new URLSearchParams();
      if (filtro) p.set('filtro', filtro);
      if (serie) p.set('serie', serie);
      if (form.q.value.trim()) p.set('q', form.q.value.trim());
      var qs = p.toString();
      history.replaceState(null, '', location.pathname + (qs ? '?' + qs : ''));
    }
  }

  var p = new URLSearchParams(location.search);
  filtro = p.get('filtro') === 'munis' ? 'munis' : '';
  form.serie.value = /^[123]$/.test(p.get('serie')) ? p.get('serie') : '';
  form.q.value = p.get('q') || '';

  botones.forEach(function (b) {
    b.addEventListener('click', function () { filtro = b.dataset.filtro; aplicar(true); });
  });
  form.addEventListener('input', function () { aplicar(true); });
  form.addEventListener('submit', function (ev) { ev.preventDefault(); });
  vacio.querySelector('button').addEventListener('click', function () {
    filtro = ''; form.serie.value = ''; form.q.value = ''; aplicar(true); form.q.focus();
  });
  form.hidden = false;
  aplicar(false);
})();
