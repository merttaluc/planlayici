/* Planlayıcı — internetsiz çalışan dijital planlayıcı.
   Bütün yazılanlar bu cihazda (localStorage) saklanır. */
(function () {
  'use strict';

  var SURUM = '1.0';
  var ANAHTAR = 'planlayici-veri-v1';

  // ------------------------------------------------------------------ sabitler
  var AYLAR = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık'];
  var AY_KISA = ['Oca', 'Şub', 'Mar', 'Nis', 'May', 'Haz', 'Tem', 'Ağu', 'Eyl', 'Eki', 'Kas', 'Ara'];
  var GUNLER = ['Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi', 'Pazar'];
  var GUN_KISA = ['Pt', 'Sa', 'Ça', 'Pe', 'Cu', 'Ct', 'Pz'];
  var TEMALAR = {
    lavanta: ['#9A85CE', '#EEE8F8'], pembe: ['#DC8FAB', '#FBEAF0'], mint: ['#6FB896', '#E5F4EC'],
    mavi: ['#6F9BD2', '#E6EEF9'], bej: ['#BFA27C', '#F6EFE4'], terrakota: ['#C46F4A', '#F8E7DE'],
    kahve: ['#86604C', '#EFE5DF'], gri: ['#767E8A', '#ECEEF1']
  };
  var RUH = [
    { ad: 'Çok kötü', renk: '#E89C9C' }, { ad: 'Kötü', renk: '#F3C196' }, { ad: 'Normal', renk: '#F2DF98' },
    { ad: 'İyi', renk: '#B7DD9C' }, { ad: 'Harika', renk: '#8ED2BF' }
  ];
  var KATEGORILER = ['Market', 'Fatura', 'Kira', 'Ulaşım', 'Yemek', 'Sağlık', 'Giyim', 'Eğlence', 'Eğitim', 'Diğer'];
  var HEDEF_ALAN = ['Kişisel', 'Sağlık', 'Kariyer / Okul', 'Finans', 'İlişkiler', 'Öğrenme', 'Ev', 'Seyahat'];

  // Dini bayramlar takvim tahminidir
  var DINI = {
    2026: { '03-19': 'Ramazan B. Arifesi', '03-20': 'Ramazan Bayramı 1', '03-21': 'Ramazan Bayramı 2', '03-22': 'Ramazan Bayramı 3',
            '05-26': 'Kurban B. Arifesi', '05-27': 'Kurban Bayramı 1', '05-28': 'Kurban Bayramı 2', '05-29': 'Kurban Bayramı 3', '05-30': 'Kurban Bayramı 4' },
    2027: { '03-08': 'Ramazan B. Arifesi', '03-09': 'Ramazan Bayramı 1', '03-10': 'Ramazan Bayramı 2', '03-11': 'Ramazan Bayramı 3',
            '05-15': 'Kurban B. Arifesi', '05-16': 'Kurban Bayramı 1', '05-17': 'Kurban Bayramı 2', '05-18': 'Kurban Bayramı 3', '05-19': 'Kurban Bayramı 4' },
    2028: { '02-25': 'Ramazan B. Arifesi', '02-26': 'Ramazan Bayramı 1', '02-27': 'Ramazan Bayramı 2', '02-28': 'Ramazan Bayramı 3',
            '05-04': 'Kurban B. Arifesi', '05-05': 'Kurban Bayramı 1', '05-06': 'Kurban Bayramı 2', '05-07': 'Kurban Bayramı 3', '05-08': 'Kurban Bayramı 4' }
  };
  var SABIT = {
    '01-01': ['Yılbaşı', 1], '02-14': ['Sevgililer Günü', 0], '03-08': ['Kadınlar Günü', 0],
    '04-23': ['23 Nisan', 1], '05-01': ['Emek ve Dayanışma Günü', 1], '05-19': ['19 Mayıs', 1],
    '07-15': ['Demokrasi ve Milli Birlik Günü', 1], '08-30': ['Zafer Bayramı', 1],
    '10-28': ['Cumhuriyet B. Arifesi', 1], '10-29': ['Cumhuriyet Bayramı', 1],
    '11-10': ["Atatürk'ü Anma Günü", 0], '11-24': ['Öğretmenler Günü', 0], '12-31': ['Yılbaşı Gecesi', 0]
  };
  var ozelOnbellek = {};
  function ozelGunler(y) {
    if (ozelOnbellek[y]) return ozelOnbellek[y];
    var o = {};
    Object.keys(SABIT).forEach(function (k) { o[k] = [SABIT[k][0], SABIT[k][1]]; });
    var d = DINI[y] || {};
    Object.keys(d).forEach(function (k) { o[k] = o[k] ? [d[k] + ' · ' + o[k][0], 1] : [d[k], 1]; });
    o[pazarBul(y, 5, 2)] = ['Anneler Günü', 0];
    o[pazarBul(y, 6, 3)] = ['Babalar Günü', 0];
    return (ozelOnbellek[y] = o);
  }
  function pazarBul(y, ay, kacinci) {
    var g = new Date(y, ay - 1, 1);
    var ilk = 1 + (7 - g.getDay()) % 7;
    return iki(ay) + '-' + iki(ilk + 7 * (kacinci - 1));
  }
  function ozel(d) { return ozelGunler(d.getFullYear())[iki(d.getMonth() + 1) + '-' + iki(d.getDate())]; }

  // ------------------------------------------------------------------ veri
  var D = {};
  try { D = JSON.parse(localStorage.getItem(ANAHTAR) || '{}') || {}; } catch (e) { D = {}; }
  var kayitZaman = null;
  function al(k) { return D[k]; }
  function koy(k, v) {
    if (v === '' || v === null || v === undefined || v === false) delete D[k]; else D[k] = v;
    clearTimeout(kayitZaman);
    kayitZaman = setTimeout(kaydet, 350);
  }
  function kaydet() {
    clearTimeout(kayitZaman);
    try { localStorage.setItem(ANAHTAR, JSON.stringify(D)); }
    catch (e) { bildir('Kaydedilemedi: cihazda yer kalmamış olabilir'); }
  }
  window.addEventListener('pagehide', kaydet);
  document.addEventListener('visibilitychange', function () { if (document.hidden) kaydet(); });
  if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(function () {});

  // ------------------------------------------------------------------ tarih
  function iki(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + iki(d.getMonth() + 1) + '-' + iki(d.getDate()); }
  function coz(s) { var p = s.split('-').map(Number); return new Date(p[0], (p[1] || 1) - 1, p[2] || 1); }
  function ekle(d, n) { var x = new Date(d); x.setDate(x.getDate() + n); return x; }
  function gi(d) { return (d.getDay() + 6) % 7; } // Pazartesi = 0
  function pazartesi(d) { return ekle(d, -gi(d)); }
  function haftaNo(d) {
    var t = new Date(d.getFullYear(), d.getMonth(), d.getDate());
    t.setDate(t.getDate() + 3 - gi(t));
    var ilk = new Date(t.getFullYear(), 0, 4);
    return 1 + Math.round(((t - ilk) / 864e5 - 3 + gi(ilk)) / 7);
  }
  function ayGun(y, m) { return new Date(y, m, 0).getDate(); }
  function ym(y, m) { return y + '-' + iki(m); }
  function bugun() { var n = new Date(); return new Date(n.getFullYear(), n.getMonth(), n.getDate()); }
  function ayninSatirlari(y, m) {
    var bas = pazartesi(new Date(y, m - 1, 1)), son = new Date(y, m, 0), r = [];
    for (var g = bas; g <= son; g = ekle(g, 7)) {
      var s = []; for (var i = 0; i < 7; i++) s.push(ekle(g, i)); r.push(s);
    }
    return r;
  }
  function uzunTarih(d) { return d.getDate() + ' ' + AYLAR[d.getMonth()] + ' ' + d.getFullYear(); }
  function kisaTarih(d) { return d.getDate() + ' ' + AY_KISA[d.getMonth()]; }

  function plYili() {
    var y = al('ayar:yil');
    if (y) return y;
    var b = bugun().getFullYear();
    return b < 2027 ? 2027 : b;
  }

  // ------------------------------------------------------------------ yardımcılar
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function ayRenk(m) { return 'var(--a' + m + ')'; }
  function sayi(v) {
    if (v == null || v === '') return 0;
    var s = String(v).replace(/[^\d,.\-]/g, '');
    if (s.indexOf(',') >= 0) s = s.replace(/\./g, '').replace(',', '.');
    else if (/^-?\d{1,3}(\.\d{3})+$/.test(s)) s = s.replace(/\./g, ''); // 45.000 = kırk beş bin
    var n = parseFloat(s); return isNaN(n) ? 0 : n;
  }
  function para(n) { return n.toLocaleString('tr-TR', { minimumFractionDigits: 0, maximumFractionDigits: 2 }) + ' ₺'; }

  function inp(k, ph, cls, tip) {
    return '<input class="' + (cls || 'satir') + '" data-k="' + k + '" value="' + esc(al(k)) + '" placeholder="' + esc(ph || '') + '"' + (tip ? ' type="' + tip + '"' : '') + ' autocomplete="off">';
  }
  function ta(k, ph, cls, rows) {
    return '<textarea class="' + (cls || 'cizgili') + '" data-k="' + k + '" placeholder="' + esc(ph || '') + '" rows="' + (rows || 4) + '">' + esc(al(k)) + '</textarea>';
  }
  function chk(k, ph) {
    var on = !!al(k + ':c');
    return '<label class="chk' + (on ? ' bitti' : '') + '"><input type="checkbox" data-k="' + k + ':c"' + (on ? ' checked' : '') + '>' + inp(k, ph) + '</label>';
  }
  function liste(on, n, ph) { var h = ''; for (var i = 0; i < n; i++) h += chk(on + i, ph); return h; }
  function kutu(baslik, ic, cls, stil) {
    return '<section class="kutu ' + (cls || '') + '"' + (stil ? ' style="' + stil + '"' : '') + '>' + (baslik ? '<h3>' + baslik + '</h3>' : '') + ic + '</section>';
  }
  function ust(baslik, alt, sol, sag) {
    return '<div class="ust">' + (sol || '') + '<h1>' + baslik + (alt ? '<span class="alt">' + alt + '</span>' : '') + '</h1>' + (sag || '') + '</div>';
  }
  function ok(href, yon) { return '<a class="ok" href="' + href + '" aria-label="' + (yon < 0 ? 'önceki' : 'sonraki') + '">' + (yon < 0 ? '‹' : '›') + '</a>'; }
  function dugme(href, s, cls) { return '<a class="dugme ' + (cls || '') + '" href="' + href + '">' + s + '</a>'; }

  function surat(v) {
    var k = (v - 3) * 2.2;
    return '<svg viewBox="0 0 24 24"><circle class="y" cx="12" cy="12" r="10.5"/><circle class="g" cx="8.6" cy="10" r="1.15"/><circle class="g" cx="15.4" cy="10" r="1.15"/><path d="M7.6 15.6 Q12 ' + (15.6 + k) + ' 16.4 15.6"/></svg>';
  }
  function bardakSvg() { return '<svg viewBox="0 0 24 30"><path d="M3 3h18l-2.6 24H5.6z"/></svg>'; }

  function gunVeriVar() {
    var s = {};
    for (var k in D) if (k.charCodeAt(0) === 100 && k[11] === ':') s[k.slice(1, 11)] = 1;
    return s;
  }

  function mini(y, m, secili, veri) {
    var h = '<div class="mini"><a class="mb" href="#/ay/' + ym(y, m) + '">' + AYLAR[m - 1] + '</a><div class="mg">';
    GUN_KISA.forEach(function (g) { h += '<span>' + g + '</span>'; });
    var ilk = gi(new Date(y, m - 1, 1));
    for (var i = 0; i < ilk; i++) h += '<i></i>';
    var n = ayGun(y, m);
    for (var d = 1; d <= n; d++) {
      var t = new Date(y, m - 1, d), s = iso(t), oz = ozel(t), c = [];
      if (secili && s === secili) c.push('sec');
      if (veri && veri[s]) c.push('var');
      if (oz && oz[1]) c.push('tatil');
      h += '<a href="#/gun/' + s + '" class="' + c.join(' ') + '"' + (oz ? ' title="' + esc(oz[0]) + '"' : '') + '>' + d + '</a>';
    }
    return h + '</div></div>';
  }

  // ------------------------------------------------------------------ görünümler
  var hesapla = null; // görünümün canlı toplamları

  var V = {};

  // Ana sayfa / içindekiler
  V.ana = function () {
    var y = plYili(), b = bugun(), bs = iso(b);
    var h = '<div class="yayilim"><div class="sutun">';
    h += '<div class="kapak" style="background:var(--acik)"><div class="yil">' + y + '</div><div class="ad">Planlayıcı</div>' +
      '<div style="margin-top:14px;max-width:70%">' + inp('ayar:isim', 'bu planlayıcı şuna ait…', 'satir') + '</div></div>';
    h += kutu('Bugün · ' + uzunTarih(b) + ' · ' + GUNLER[gi(b)],
      '<div style="margin-bottom:6px">' + [0, 1, 2].map(function (i) { return '<div class="chk"><span class="no">' + (i + 1) + '</span>' + inp('d' + bs + ':o' + i, i ? '' : 'günün en önemli işi') + '</div>'; }).join('') + '</div>' +
      '<div class="dugmeler" style="margin-top:10px">' + dugme('#/gun/' + bs, 'Bugünün sayfası', 'dolu') + dugme('#/hafta/' + iso(pazartesi(b)), 'Bu hafta') + dugme('#/ay/' + ym(b.getFullYear(), b.getMonth() + 1), 'Bu ay') + '</div>');
    var ayh = '<div class="aytablo">';
    for (var m = 1; m <= 12; m++) {
      var k = ym(y, m);
      ayh += '<span>' + AYLAR[m - 1] + '</span>' + dugme('#/ay/' + k, 'Aylık') + dugme('#/hafta/' + iso(pazartesi(new Date(y, m - 1, 1))), 'Haftalık') +
        dugme('#/aliskanlik/' + k, 'Alışkanlık') + dugme('#/butce/' + k, 'Bütçe');
    }
    h += kutu('Aylar', ayh + '</div>');
    h += '</div><div class="sutun">';
    function grup(ad, ogeler) {
      return '<div class="grup"><h4>' + ad + '</h4><div class="dugmeler">' + ogeler.map(function (o) { return dugme(o[1], o[0]); }).join('') + '</div></div>';
    }
    h += grup('Yıllık', [[y + ' Takvim', '#/yil'], ['Yıllık Hedefler', '#/hedefler'], ['Vizyon ve Mektup', '#/vizyon'], ['Özel Günler', '#/ozel']]);
    h += grup('Takip', [['Yıllık Ruh Hali', '#/ruhhali'], ['Alışkanlıklar', '#/aliskanlik/' + ym(b.getFullYear() === y ? y : y, b.getFullYear() === y ? b.getMonth() + 1 : 1)], ['Sağlık', '#/saglik'], ['Okuma', '#/liste/kitap']]);
    h += grup('Finans', [['Yıllık Bütçe', '#/finans'], ['Birikim Hedefleri', '#/finans'], ['Borç Takibi', '#/liste/borc']]);
    h += grup('Listeler', LISTELER_SIRA.map(function (k) { return [LISTE[k].ad, '#/liste/' + k]; }));
    h += grup('Diğer', [['Notlar', '#/notlar'], ['Ayarlar ve Yedek', '#/ayarlar']]);
    // yaklaşan özel günler
    var yak = [], g = b;
    for (var i = 0; i < 60 && yak.length < 5; i++, g = ekle(g, 1)) { var o = ozel(g); if (o) yak.push('<a class="chk" style="padding:7px 0" href="#/gun/' + iso(g) + '"><span style="width:62px;color:var(--ana);font-weight:500;font-size:13px">' + kisaTarih(g) + '</span><span style="font-size:13.5px">' + esc(o[0]) + '</span></a>'); }
    if (yak.length) h += kutu('Yaklaşan özel günler', yak.join(''));
    h += '</div></div>';
    return h;
  };

  // Yıl
  V.yil = function () {
    var y = plYili(), veri = gunVeriVar(), h = '';
    h += ust(y + ' Takvim', 'güne dokun, o günün sayfası açılır', '', '<div class="dugmeler">' + '<button class="ok" data-yil="-1">‹</button><button class="ok" data-yil="1">›</button></div>');
    h += '<div class="yilgrid">';
    for (var m = 1; m <= 12; m++) h += mini(y, m, iso(bugun()), veri);
    h += '</div><div class="izgara2" style="margin-top:18px">' + kutu('Yılın notları', ta('y' + y + ':notlar', '', 'cizgili', 6)) + kutu('Önemli tarihler', ta('y' + y + ':tarihler', '', 'cizgili', 6)) + '</div>';
    return h;
  };

  // Ay
  V.ay = function (arg) {
    var p = (arg || '').split('-').map(Number), y = p[0] || plYili(), m = p[1] || 1;
    var k = 'm' + ym(y, m), onc = new Date(y, m - 2, 1), son = new Date(y, m, 1), b = iso(bugun());
    var h = '<div class="aygrid">';
    h += '<div class="ayust" style="background:' + ayRenk(m) + '">' + ok('#/ay/' + ym(onc.getFullYear(), onc.getMonth() + 1), -1) + '<b style="text-align:center">' + AYLAR[m - 1] + ' <small style="font-weight:400;font-size:14px">' + y + '</small></b>' + ok('#/ay/' + ym(son.getFullYear(), son.getMonth() + 1), 1) + '</div><div class="sutun yan">';
    h += kutu('Önemliler', ta(k + ':onem', '', 'cizgili', 3));
    h += kutu('Hedefler', liste(k + ':h', 4, ''));
    h += kutu('Yapılacaklar', liste(k + ':y', 8, ''));
    h += kutu('Notlar', ta(k + ':not', '', 'cizgili', 4));
    h += '<div class="dugmeler">' + dugme('#/aliskanlik/' + ym(y, m), 'Alışkanlık Takibi') + dugme('#/butce/' + ym(y, m), 'Aylık Bütçe') + '</div>';
    h += '</div><div class="takvimkap"><div class="takvim"><div class="gb"></div>';
    GUNLER.forEach(function (g, i) { h += '<div class="gb">' + (innerWidth < 760 ? GUN_KISA[i] : g) + '</div>'; });
    ayninSatirlari(y, m).forEach(function (sat) {
      var hn = haftaNo(sat[3]);
      h += '<a class="hno" href="#/hafta/' + iso(sat[0]) + '" title="Hafta ' + hn + '"><span style="background:' + ayRenk(m) + '">H' + hn + '</span></a>';
      sat.forEach(function (g, i) {
        if (g.getMonth() !== m - 1) { h += '<div class="hucre bos"></div>'; return; }
        var s = iso(g), dk = 'd' + s, oz = ozel(g), not = al(dk + ':hn') || al(dk + ':o0') || '';
        var top = 0, bit = 0;
        for (var t = 0; t < 10; t++) if (al(dk + ':t' + t)) { top++; if (al(dk + ':t' + t + ':c')) bit++; }
        var ruh = al(dk + ':m');
        h += '<a class="hucre' + (i >= 5 ? ' hs' : '') + (s === b ? ' bugun' : '') + '" href="#/gun/' + s + '"><div class="gn"><span>' + g.getDate() + '</span></div>' +
          (oz ? '<div class="oz">' + esc(oz[0]) + '</div>' : '') + (not ? '<div class="on">' + esc(not) + '</div>' : '') +
          '<div class="rozet">' + (not ? '<i class="nokta notvar" style="background:var(--ana)"></i>' : '') + (ruh ? '<i class="nokta" style="background:' + RUH[ruh - 1].renk + '"></i>' : '') + (top ? '✓ ' + bit + '/' + top : '') + '</div></a>';
      });
    });
    h += '</div></div></div>';
    return h;
  };

  // Hafta
  V.hafta = function (arg) {
    var pzt = pazartesi(arg ? coz(arg) : bugun()), pzr = ekle(pzt, 6), per = ekle(pzt, 3);
    var m = per.getMonth() + 1, y = per.getFullYear(), k = 'w' + iso(pzt), hn = haftaNo(per);
    var h = ust('Hafta ' + hn, kisaTarih(pzt) + ' – ' + kisaTarih(pzr) + ' ' + pzr.getFullYear(), ok('#/hafta/' + iso(ekle(pzt, -7)), -1),
      ok('#/hafta/' + iso(ekle(pzt, 7)), 1) + dugme('#/ay/' + ym(y, m), AYLAR[m - 1]));
    function gunKart(i) {
      var g = ekle(pzt, i), s = iso(g), oz = ozel(g), mm = g.getMonth() + 1;
      return '<div class="gunkart"><a class="gbas" href="#/gun/' + s + '" style="background:' + ayRenk(mm) + '"><b>' + g.getDate() + '</b><small>' + GUNLER[i] + '<br>' + AYLAR[g.getMonth()] + '</small></a>' +
        (oz ? '<div class="oz">' + esc(oz[0]) + '</div>' : '') + ta('d' + s + ':hn', '', 'cizgili', 8) + '</div>';
    }
    h += '<div class="yayilim"><div class="sutun"><div class="gunler sol3">' + gunKart(0) + gunKart(1) + gunKart(2) + '</div>';
    h += '<div class="izgara2">' + kutu('Haftanın odağı', ta(k + ':odak', '', 'cizgili', 3)) + kutu('Öncelikler', liste(k + ':o', 4, '')) + '</div>';
    // alışkanlıklar (ayın alışkanlıklarıyla aynı kayıt)
    var mk = 'm' + ym(y, m), al_h = '<div class="kaydir"><table class="al"><tr><th></th>' + GUN_KISA.map(function (g) { return '<th>' + g + '</th>'; }).join('') + '</tr>';
    var adli = 0;
    for (var a = 0; a < 10; a++) {
      var ad = al(mk + ':al' + a); if (!ad) continue; adli++;
      al_h += '<tr><td class="ad" style="min-width:110px">' + esc(ad) + '</td>';
      for (var i = 0; i < 7; i++) {
        var g = ekle(pzt, i), kk = 'm' + ym(g.getFullYear(), g.getMonth() + 1) + ':al' + a + ':' + g.getDate();
        al_h += '<td><button class="top' + (al(kk) ? ' on' : '') + '" data-tog="' + kk + '" aria-label="' + esc(ad) + ' ' + GUNLER[i] + '"></button></td>';
      }
      al_h += '</tr>';
    }
    al_h += '</table></div>';
    if (!adli) al_h = '<p class="ipucu">Alışkanlıklarını ' + dugme('#/aliskanlik/' + ym(y, m), AYLAR[m - 1] + ' alışkanlık sayfasına', 'kucuk') + ' yaz, burada her gün işaretleyebilirsin.</p>';
    h += kutu('Alışkanlıklar', al_h);
    h += '</div><div class="sutun"><div class="gunler">' + gunKart(3) + gunKart(4) + gunKart(5) + gunKart(6) + '</div>';
    h += '<div class="izgara2">' + kutu('Yapılacaklar', liste(k + ':t', 6, '')) + kutu('Notlar', ta(k + ':n', '', 'cizgili', 6)) + '</div>';
    h += '</div></div>';
    return h;
  };

  // Gün
  V.gun = function (arg) {
    var g = arg ? coz(arg) : bugun(), s = iso(g), k = 'd' + s, m = g.getMonth() + 1, oz = ozel(g);
    var yg = Math.round((g - new Date(g.getFullYear(), 0, 1)) / 864e5) + 1;
    var h = '<div class="yayilim"><div class="sutun">';
    h += '<div class="gunbas" style="background:' + ayRenk(m) + '">' + ok('#/gun/' + iso(ekle(g, -1)), -1) +
      '<div class="buyuk">' + g.getDate() + '</div><div style="flex:1"><div class="ay">' + AYLAR[m - 1] + ' ' + g.getFullYear() + '</div><small>' + GUNLER[gi(g)] + ' · ' + yg + '. gün · hafta ' + haftaNo(g) + '</small>' +
      (oz ? '<small style="font-weight:600;margin-top:2px">' + esc(oz[0]) + '</small>' : '') + '</div>' + ok('#/gun/' + iso(ekle(g, 1)), 1) + '</div>';
    h += '<div class="dugmeler">' + dugme('#/hafta/' + iso(pazartesi(g)), 'Hafta ' + haftaNo(g)) + dugme('#/ay/' + ym(g.getFullYear(), m), AYLAR[m - 1]) + (s !== iso(bugun()) ? dugme('#/gun/' + iso(bugun()), 'Bugün') : '') + '</div>';
    h += kutu('Günün öncelikleri', [0, 1, 2].map(function (i) { return '<div class="chk"><span class="no">' + (i + 1) + '</span>' + inp(k + ':o' + i, '') + '</div>'; }).join(''));
    h += kutu('Takvimde görünecek kısa not', inp(k + ':hn', 'ör. Doktor 14:00, Ayşe\'nin doğum günü'));
    var ruh = al(k + ':m'), su = al(k + ':su') || 0;
    h += '<div class="izgara2">' + kutu('Ruh hali', '<div class="suratlar">' + RUH.map(function (r, i) {
      return '<button class="surat' + (ruh === i + 1 ? ' sec' : '') + '" data-set="' + k + ':m" data-val="' + (i + 1) + '" title="' + r.ad + '" style="' + (ruh === i + 1 ? 'background:' + r.renk : '') + '">' + surat(i + 1) + '</button>';
    }).join('') + '</div>') +
      kutu('Su takibi · ' + su + '/8', '<div class="bardaklar">' + [1, 2, 3, 4, 5, 6, 7, 8].map(function (n) {
        return '<button class="bardak' + (su >= n ? ' on' : '') + '" data-su="' + k + ':su" data-val="' + n + '" aria-label="' + n + ' bardak">' + bardakSvg() + '</button>';
      }).join('') + '</div>') + '</div>';
    h += kutu('Uyku', '<div class="uyku"><span>yattım</span>' + inp(k + ':uy', '', 'x', 'time') + '<span>kalktım</span>' + inp(k + ':ka', '', 'x', 'time') + '</div>');
    h += kutu('Şükran', ta(k + ':sk', 'bugün neye minnettarım?', 'cizgili', 3));
    h += '</div><div class="sutun">';
    var sa = '<div class="saatler">';
    for (var i = 6; i <= 23; i++) sa += '<label>' + iki(i) + ':00</label>' + inp(k + ':s' + iki(i), '');
    h += kutu('Saat planı', sa + '</div>');
    h += '<div class="izgara2">' + kutu('Yapılacaklar', liste(k + ':t', 10, '')) + kutu('Notlar', ta(k + ':n', '', 'cizgili', 10)) + '</div>';
    h += '</div></div>';
    return h;
  };

  // Alışkanlık
  V.aliskanlik = function (arg) {
    var p = (arg || '').split('-').map(Number), y = p[0] || plYili(), m = p[1] || 1, k = 'm' + ym(y, m), n = ayGun(y, m);
    var onc = new Date(y, m - 2, 1), son = new Date(y, m, 1);
    var h = ust(AYLAR[m - 1] + ' · Alışkanlıklar', y + ' · yaptığın günün yuvarlağına dokun',
      ok('#/aliskanlik/' + ym(onc.getFullYear(), onc.getMonth() + 1), -1), ok('#/aliskanlik/' + ym(son.getFullYear(), son.getMonth() + 1), 1) + dugme('#/ay/' + ym(y, m), 'Aylık plan'));
    var t = '<div class="kaydir"><table class="al"><tr><th></th>';
    for (var d = 1; d <= n; d++) { var g = new Date(y, m - 1, d); t += '<th><small>' + GUN_KISA[gi(g)] + '</small>' + d + '</th>'; }
    t += '<th>Σ</th></tr>';
    var renkler = ['#B9A7E8', '#9FB4F0', '#8FC9EE', '#8DD6CF', '#A3D9A6', '#CFE08F', '#F0D27F', '#F3B884', '#EE9F8E', '#EC97B3'];
    for (var a = 0; a < 10; a++) {
      t += '<tr style="--renk:' + renkler[a] + '"><td class="ad"><input data-k="' + k + ':al' + a + '" value="' + esc(al(k + ':al' + a)) + '" placeholder="' + (a ? '' : 'ör. 10.000 adım') + '"></td>';
      for (d = 1; d <= n; d++) {
        var kk = k + ':al' + a + ':' + d;
        t += '<td><button class="top' + (al(kk) ? ' on' : '') + '" data-tog="' + kk + '"></button></td>';
      }
      t += '<td class="say" data-say="' + a + '"></td></tr>';
    }
    t += '<tr><td class="ad" style="color:var(--soluk);font-size:11px">RUH HALİ</td>';
    for (d = 1; d <= n; d++) {
      var r = al('d' + ym(y, m) + '-' + iki(d) + ':m');
      t += '<td><a href="#/gun/' + ym(y, m) + '-' + iki(d) + '" class="top" style="' + (r ? 'background:' + RUH[r - 1].renk + ';border-color:' + RUH[r - 1].renk : '') + '"></a></td>';
    }
    t += '<td></td></tr></table></div>';
    h += kutu('', t);
    h += '<div class="izgara2" style="margin-top:14px">' + kutu('Bu ay neler iyi gitti?', ta(k + ':iyi', '', 'cizgili', 4)) + kutu('Gelecek ay neyi değiştireceğim?', ta(k + ':degis', '', 'cizgili', 4)) + '</div>';
    hesapla = function () {
      for (var a = 0; a < 10; a++) {
        var c = 0; for (var d = 1; d <= n; d++) if (al(k + ':al' + a + ':' + d)) c++;
        var el = document.querySelector('[data-say="' + a + '"]'); if (el) el.textContent = c || '';
      }
    };
    return h;
  };

  // Yıllık ruh hali
  V.ruhhali = function () {
    var y = plYili(), h = ust(y + ' · Ruh Hali', 'günlük sayfada seçtiğin ruh hali burada renklenir');
    var p = '<div class="pikseller"><span></span>' + AY_KISA.map(function (a) { return '<span>' + a + '</span>'; }).join('');
    var say = [0, 0, 0, 0, 0];
    for (var d = 1; d <= 31; d++) {
      p += '<span>' + d + '</span>';
      for (var m = 1; m <= 12; m++) {
        if (d > ayGun(y, m)) { p += '<i></i>'; continue; }
        var s = ym(y, m) + '-' + iki(d), r = al('d' + s + ':m');
        if (r) say[r - 1]++;
        p += '<a href="#/gun/' + s + '" style="' + (r ? 'background:' + RUH[r - 1].renk + ';border-color:' + RUH[r - 1].renk : '') + '" title="' + d + ' ' + AYLAR[m - 1] + '"></a>';
      }
    }
    var top = say.reduce(function (a, b) { return a + b; }, 0);
    var an = '<div class="anahtar">' + RUH.map(function (r, i) { return '<div><i class="nokta" style="background:' + r.renk + '"></i>' + r.ad + '<span style="margin-left:auto;color:var(--soluk)">' + say[i] + ' gün</span></div>'; }).join('') + '</div>';
    h += '<div class="yayilim"><div class="sutun">' + kutu('', p + '</div>') + '</div><div class="sutun">' + kutu('Renk anahtarı', an) +
      kutu('Özet', top ? RUH.map(function (r, i) { return '<div class="kat"><span>' + r.ad + '</span><div class="cubuk"><i style="width:' + (say[i] / top * 100) + '%;background:' + r.renk + '"></i></div><span>%' + Math.round(say[i] / top * 100) + '</span></div>'; }).join('') : '<p class="ipucu">Henüz ruh hali seçilmemiş. Günlük sayfadaki yüzlerden birine dokun.</p>') +
      kutu('Yıl boyunca fark ettiklerim', ta('y' + y + ':ruhnot', '', 'cizgili', 8)) + '</div></div>';
    return h;
  };

  // Hedefler
  V.hedefler = function () {
    var y = plYili(), h = ust(y + ' · Yıllık Hedefler', y + ' yılında neleri başarmak istiyorum?');
    h += kutu('Yılın kelimesi', inp('y' + y + ':kelime', 'ör. denge, cesaret, sağlık'));
    h += '<div class="izgara4" style="margin-top:14px">';
    HEDEF_ALAN.forEach(function (a, i) { h += kutu(a, liste('y' + y + ':h' + i + ':', 5, '')); });
    return h + '</div>';
  };

  V.vizyon = function () {
    var y = plYili();
    return ust('Vizyon ve Mektup') + '<div class="yayilim"><div class="sutun">' +
      kutu('Vizyon panom', ta('y' + y + ':vizyon', 'Hayal ettiğin yıl nasıl görünüyor? Nerede yaşıyorsun, ne yapıyorsun, nasıl hissediyorsun?', 'cizgili', 14)) +
      kutu('Yılın özeti (yıl sonunda doldur)', ['En güzel anım', 'En çok gurur duyduğum şey', 'Öğrendiğim en önemli ders', 'Bırakmak istediklerim'].map(function (s, i) {
        return '<div style="font-size:12px;color:var(--soluk);margin-top:8px">' + s + '</div>' + inp('y' + y + ':oz' + i, '');
      }).join('')) +
      '</div><div class="sutun">' + kutu('Kendime mektup · 31 Aralık ' + y + '\'de oku', ta('y' + y + ':mektup', 'Sevgili ben,', 'cizgili', 22)) + '</div></div>';
  };

  V.ozel = function () {
    var y = plYili(), o = ozelGunler(y);
    var satir = Object.keys(o).sort().map(function (k) {
      var g = coz(y + '-' + k);
      return '<a class="chk" style="padding:8px 0" href="#/gun/' + iso(g) + '"><span style="width:110px;font-weight:500;font-size:13.5px;' + (o[k][1] ? 'color:var(--ana)' : '') + '">' + g.getDate() + ' ' + AYLAR[g.getMonth()] + '</span><span style="width:90px;color:var(--soluk);font-size:12.5px">' + GUNLER[gi(g)] + '</span><span style="font-size:13.5px">' + esc(o[k][0]) + '</span></a>';
    }).join('');
    var benim = '<div class="izgara3">' + AYLAR.map(function (a, i) { return kutu(a, ta('y' + y + ':dg' + i, 'doğum günleri, yıldönümleri…', 'cizgili', 3)); }).join('') + '</div>';
    return ust(y + ' · Özel Günler', 'renkli olanlar resmi tatil' + (DINI[y] ? ' · dini bayram tarihleri tahminidir' : ' · bu yıl için dini bayramlar ekli değil')) +
      '<div class="yayilim"><div class="sutun">' + kutu('', satir) + '</div><div class="sutun"><h3 style="margin:0;font-weight:500">Benim günlerim</h3>' + benim + '</div></div>';
  };

  // Bütçe
  V.butce = function (arg) {
    var p = (arg || '').split('-').map(Number), y = p[0] || plYili(), m = p[1] || 1, k = 'm' + ym(y, m);
    var onc = new Date(y, m - 2, 1), son = new Date(y, m, 1);
    var h = ust(AYLAR[m - 1] + ' · Bütçe', String(y), ok('#/butce/' + ym(onc.getFullYear(), onc.getMonth() + 1), -1), ok('#/butce/' + ym(son.getFullYear(), son.getMonth() + 1), 1) + dugme('#/finans', 'Yıllık özet'));
    h += '<div class="izgara4">' + [['Gelir', 'gelir', 'var(--a5)'], ['Gider', 'gider', 'var(--a9)'], ['Birikim', 'birikim', 'var(--a3)'], ['Kalan', 'kalan', 'var(--a7)']].map(function (x) {
      return '<div class="kart" style="background:' + x[2] + '"><small>' + x[0] + '</small><b data-top="' + x[1] + '">0 ₺</b></div>';
    }).join('') + '</div>';
    h += '<div class="yayilim" style="margin-top:16px"><div class="sutun">';
    h += kutu('Gelirler', listeTablo(k + ':gelir', [{ f: 'a', ad: 'Kaynak', w: '2fr', ph: 'Maaş' }, { f: 't', ad: 'Tutar', w: '1fr', tip: 'para' }]));
    h += kutu('Birikim', listeTablo(k + ':bir', [{ f: 'a', ad: 'Nereye', w: '2fr', ph: 'Altın, fon…' }, { f: 't', ad: 'Tutar', w: '1fr', tip: 'para' }]));
    h += kutu('Kategorilere göre', '<div data-kat></div>');
    h += '</div><div class="sutun">';
    h += kutu('Giderler', listeTablo(k + ':gider', [{ f: 'g', ad: 'Gün', w: '52px', tip: 'gun' }, { f: 'a', ad: 'Açıklama', w: '2fr' }, { f: 'k', ad: 'Kategori', w: '1.2fr', tip: 'sec', ops: KATEGORILER }, { f: 't', ad: 'Tutar', w: '1fr', tip: 'para' }]));
    h += kutu('Notlar', ta(k + ':bnot', '', 'cizgili', 3));
    h += '</div></div>';
    hesapla = function () {
      var top = function (l) { return (al(l) || []).reduce(function (a, r) { return a + sayi(r.t); }, 0); };
      var gel = top(k + ':gelir'), gid = top(k + ':gider'), bir = top(k + ':bir');
      var vals = { gelir: gel, gider: gid, birikim: bir, kalan: gel - gid - bir };
      Object.keys(vals).forEach(function (x) { var el = document.querySelector('[data-top="' + x + '"]'); if (el) { el.textContent = para(vals[x]); el.classList.toggle('eksi', vals[x] < 0); } });
      var kat = {}; (al(k + ':gider') || []).forEach(function (r) { var c = r.k || 'Diğer'; kat[c] = (kat[c] || 0) + sayi(r.t); });
      var el = document.querySelector('[data-kat]');
      if (el) el.innerHTML = gid ? Object.keys(kat).sort(function (a, b) { return kat[b] - kat[a]; }).map(function (c) {
        return '<div class="kat"><span>' + esc(c) + '</span><div class="cubuk"><i style="width:' + (kat[c] / gid * 100) + '%"></i></div><span>' + para(kat[c]) + '</span></div>';
      }).join('') : '<p class="ipucu">Gider ekledikçe burada kategori dağılımı görünür.</p>';
    };
    return h;
  };

  V.finans = function () {
    var y = plYili(), tg = 0, td = 0, tb = 0;
    var t = '<table class="tablo"><thead><tr><th>Ay</th><th>Gelir</th><th>Gider</th><th>Birikim</th><th>Kalan</th></tr></thead><tbody>';
    for (var m = 1; m <= 12; m++) {
      var k = 'm' + ym(y, m), f = function (l) { return (al(k + l) || []).reduce(function (a, r) { return a + sayi(r.t); }, 0); };
      var g = f(':gelir'), d = f(':gider'), b = f(':bir'); tg += g; td += d; tb += b;
      t += '<tr><td><a href="#/butce/' + ym(y, m) + '" style="color:var(--ana)">' + AYLAR[m - 1] + '</a></td><td>' + (g ? para(g) : '–') + '</td><td>' + (d ? para(d) : '–') + '</td><td>' + (b ? para(b) : '–') + '</td><td class="' + (g - d - b < 0 ? 'eksi' : '') + '">' + (g || d || b ? para(g - d - b) : '–') + '</td></tr>';
    }
    t += '</tbody><tfoot><tr><td>Toplam</td><td>' + para(tg) + '</td><td>' + para(td) + '</td><td>' + para(tb) + '</td><td>' + para(tg - td - tb) + '</td></tr></tfoot></table>';
    var h = ust(y + ' · Finans', 'aylık bütçe sayfalarından otomatik hesaplanır');
    h += '<div class="yayilim"><div class="sutun">' + kutu('Yıllık bütçe özeti', '<div class="kaydir">' + t + '</div>') + kutu('Finans hedeflerim', ta('y' + y + ':fhedef', '', 'cizgili', 4)) + '</div><div class="sutun">';
    h += kutu('Birikim hedefleri', listeTablo('l:birikim', [{ f: 'a', ad: 'Hedef', w: '2fr', ph: 'Tatil' }, { f: 'h', ad: 'Hedef ₺', w: '1fr', tip: 'para' }, { f: 'b', ad: 'Biriken ₺', w: '1fr', tip: 'para' }]) + '<div data-ilerleme style="margin-top:12px"></div>');
    h += kutu('Borç takibi', '<p class="ipucu">' + dugme('#/liste/borc', 'Borç listesini aç', 'kucuk') + '</p>');
    h += '</div></div>';
    hesapla = function () {
      var el = document.querySelector('[data-ilerleme]'); if (!el) return;
      el.innerHTML = (al('l:birikim') || []).filter(function (r) { return r.a || r.h; }).map(function (r) {
        var o = sayi(r.h) ? Math.min(100, sayi(r.b) / sayi(r.h) * 100) : 0;
        return '<div class="kat"><span>' + esc(r.a || '—') + '</span><div class="cubuk"><i style="width:' + o + '%"></i></div><span>%' + Math.round(o) + '</span></div>';
      }).join('');
    };
    return h;
  };

  V.saglik = function () {
    var h = ust('Sağlık');
    h += '<div class="yayilim"><div class="sutun">';
    h += kutu('Bilgilerim', [['Kan grubu', 'kan'], ['Alerjiler', 'alerji'], ['Kronik durumlar', 'kronik'], ['Aile hekimi', 'hekim'], ['Acil durumda aranacak', 'acil']].map(function (x) {
      return '<div class="chk"><span style="width:150px;font-size:12.5px;color:var(--soluk)">' + x[0] + '</span>' + inp('s:' + x[1], '') + '</div>';
    }).join(''));
    h += kutu('Doktor randevuları', listeTablo('l:randevu', [{ f: 'd', ad: 'Tarih', w: '1fr', tip: 'date' }, { f: 'a', ad: 'Doktor / bölüm', w: '1.6fr' }, { f: 'n', ad: 'Not', w: '1.6fr' }]));
    h += kutu('İlaç ve vitaminler', listeTablo('l:ilac', [{ f: 'a', ad: 'İlaç', w: '1.6fr' }, { f: 'd', ad: 'Doz', w: '1fr' }, { f: 's', ad: 'Saat', w: '1fr' }]));
    h += '</div><div class="sutun">';
    h += kutu('Kilo takibi', '<div data-grafik></div>' + listeTablo('l:kilo', [{ f: 'd', ad: 'Tarih', w: '1.2fr', tip: 'date' }, { f: 'k', ad: 'Kilo', w: '1fr', tip: 'para', ph: '65,5' }, { f: 'n', ad: 'Not', w: '1.4fr' }]));
    h += kutu('Egzersiz', listeTablo('l:egzersiz', [{ f: 'd', ad: 'Tarih', w: '1.2fr', tip: 'date' }, { f: 'a', ad: 'Egzersiz', w: '1.6fr', ph: 'Yürüyüş' }, { f: 's', ad: 'Süre', w: '1fr', ph: '30 dk' }]));
    h += '</div></div>';
    hesapla = function () {
      var el = document.querySelector('[data-grafik]'); if (!el) return;
      var v = (al('l:kilo') || []).filter(function (r) { return r.d && sayi(r.k); }).sort(function (a, b) { return a.d < b.d ? -1 : 1; });
      if (v.length < 2) { el.innerHTML = '<p class="ipucu">En az iki ölçüm girince burada grafik çıkar.</p>'; return; }
      var ks = v.map(function (r) { return sayi(r.k); }), mn = Math.min.apply(0, ks) - 1, mx = Math.max.apply(0, ks) + 1, W = 400, H = 120;
      var pts = ks.map(function (k, i) { return (10 + i * (W - 20) / (ks.length - 1)).toFixed(1) + ',' + (H - 12 - (k - mn) / (mx - mn) * (H - 24)).toFixed(1); });
      el.innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" style="width:100%;height:auto"><polyline points="' + pts.join(' ') + '" fill="none" stroke="var(--ana)" stroke-width="2.2" stroke-linejoin="round"/>' +
        pts.map(function (p) { var q = p.split(','); return '<circle cx="' + q[0] + '" cy="' + q[1] + '" r="3.2" fill="#fff" stroke="var(--ana)" stroke-width="1.8"/>'; }).join('') +
        '<text x="10" y="11" font-size="10" fill="#9A96A3">' + mx.toFixed(1) + '</text><text x="10" y="' + (H - 1) + '" font-size="10" fill="#9A96A3">' + mn.toFixed(1) + '</text></svg>';
    };
    return h;
  };

  // Listeler
  var LISTE = {
    film: { ad: 'Filmler', alan: [{ f: 'a', ad: 'Film', w: '2.4fr' }, { f: 't', ad: 'Tür', w: '1fr' }, { f: 'd', ad: 'Tarih', w: '1.1fr', tip: 'date' }, { f: 'p', ad: 'Puan', w: '92px', tip: 'yildiz' }] },
    dizi: { ad: 'Diziler', alan: [{ f: 'a', ad: 'Dizi', w: '2.4fr' }, { f: 's', ad: 'Sezon', w: '.8fr' }, { f: 't', ad: 'Platform', w: '1fr' }, { f: 'p', ad: 'Puan', w: '92px', tip: 'yildiz' }] },
    kitap: { ad: 'Kitaplar', alan: [{ f: 'a', ad: 'Kitap', w: '2.2fr' }, { f: 'y', ad: 'Yazar', w: '1.4fr' }, { f: 'd', ad: 'Bitiş', w: '1.1fr', tip: 'date' }, { f: 'p', ad: 'Puan', w: '92px', tip: 'yildiz' }] },
    podcast: { ad: "Podcast'ler", alan: [{ f: 'a', ad: 'Podcast', w: '2fr' }, { f: 'b', ad: 'Bölüm', w: '1.6fr' }, { f: 'p', ad: 'Puan', w: '92px', tip: 'yildiz' }] },
    gezi: { ad: 'Gezilecek Yerler', alan: [{ f: 'c', ad: 'Gittim', w: '40px', tip: 'kutu' }, { f: 'a', ad: 'Yer', w: '2fr' }, { f: 'z', ad: 'Ne zaman', w: '1fr' }, { f: 't', ad: 'Bütçe', w: '1fr', tip: 'para' }] },
    alisveris: { ad: 'Alışveriş', alan: [{ f: 'c', ad: 'Alındı', w: '40px', tip: 'kutu' }, { f: 'a', ad: 'Ürün', w: '2fr' }, { f: 'n', ad: 'Adet', w: '.7fr' }] },
    istek: { ad: 'İstek Listesi', alan: [{ f: 'c', ad: 'Alındı', w: '40px', tip: 'kutu' }, { f: 'a', ad: 'Ne', w: '2fr' }, { f: 't', ad: 'Fiyat', w: '1fr', tip: 'para' }] },
    borc: { ad: 'Borç Takibi', alan: [{ f: 'a', ad: 'Kime / neye', w: '1.8fr' }, { f: 'h', ad: 'Toplam', w: '1fr', tip: 'para' }, { f: 'o', ad: 'Ödenen', w: '1fr', tip: 'para' }, { f: 'd', ad: 'Son tarih', w: '1.1fr', tip: 'date' }] },
    odev: { ad: 'Ödev ve Sınavlar', alan: [{ f: 'c', ad: 'Bitti', w: '40px', tip: 'kutu' }, { f: 'a', ad: 'Ders', w: '1.2fr' }, { f: 'b', ad: 'Ödev / sınav', w: '2fr' }, { f: 'd', ad: 'Tarih', w: '1.1fr', tip: 'date' }] }
  };
  var LISTELER_SIRA = ['film', 'dizi', 'kitap', 'podcast', 'gezi', 'alisveris', 'istek', 'odev'];

  V.liste = function (tur) {
    var L = LISTE[tur] || LISTE.film;
    var n = (al('l:' + tur) || []).length;
    var h = ust(L.ad, n ? n + ' kayıt' : 'satır eklemek için aşağıdaki düğmeye dokun', '', '<div class="dugmeler">' + LISTELER_SIRA.filter(function (k) { return k !== tur; }).slice(0, 4).map(function (k) { return dugme('#/liste/' + k, LISTE[k].ad, 'kucuk'); }).join('') + '</div>');
    return h + kutu('', listeTablo('l:' + tur, L.alan));
  };

  function listeTablo(lk, alan) {
    var veri = al(lk) || [];
    var cols = alan.map(function (a) { return a.w || '1fr'; }).join(' ') + ' 24px';
    var h = '<div class="liste" data-liste="' + lk + '"><div class="lbas" style="grid-template-columns:' + cols + '">' + alan.map(function (a) { return '<span>' + a.ad + '</span>'; }).join('') + '<span></span></div>';
    veri.forEach(function (r, i) {
      h += '<div class="lsat" style="grid-template-columns:' + cols + '">';
      alan.forEach(function (a) {
        var v = r[a.f] == null ? '' : r[a.f], at = ' data-l="' + lk + '" data-i="' + i + '" data-f="' + a.f + '"';
        if (a.tip === 'yildiz') {
          h += '<div class="yildizlar">' + [1, 2, 3, 4, 5].map(function (s) { return '<button class="' + (v >= s ? 'on' : '') + '" data-yildiz="' + s + '"' + at + ' aria-label="' + s + ' yıldız">★</button>'; }).join('') + '</div>';
        } else if (a.tip === 'sec') {
          h += '<select' + at + '><option value=""></option>' + a.ops.map(function (o) { return '<option' + (o === v ? ' selected' : '') + '>' + o + '</option>'; }).join('') + '</select>';
        } else if (a.tip === 'kutu') {
          h += '<label class="chk" style="border:0"><input type="checkbox"' + at + (v ? ' checked' : '') + '></label>';
        } else {
          var t = a.tip === 'date' ? 'date' : 'text', im = a.tip === 'para' ? ' inputmode="decimal"' : a.tip === 'gun' ? ' inputmode="numeric"' : '';
          h += '<input type="' + t + '"' + im + at + ' value="' + esc(v) + '" placeholder="' + esc(a.ph || (i ? '' : a.ad)) + '">';
        }
      });
      h += '<button class="sil" data-sil="' + i + '" data-l="' + lk + '" aria-label="satırı sil">×</button></div>';
    });
    return h + '<button class="dugme ekle" data-ekle="' + lk + '">+ satır ekle</button></div>';
  }

  // Notlar
  V.notlar = function () {
    var n = al('notlar') || [];
    var h = ust('Notlar', n.length + ' not', '', '<button class="dugme dolu" data-yeninot>+ yeni not</button>');
    h += '<div class="izgara3">' + n.slice().reverse().map(function (x) {
      return '<a class="not-kart" href="#/not/' + x.id + '"><b>' + esc(x.b || 'Başlıksız not') + '</b><small>' + esc((x.m || '').slice(0, 90)) + '</small><br><small>' + esc(x.t || '') + '</small></a>';
    }).join('') + '</div>';
    if (!n.length) h += '<p class="ipucu">Henüz not yok. Yukarıdaki düğmeyle ilk notunu oluştur.</p>';
    return h;
  };
  V.not = function (id) {
    var n = al('notlar') || [], x = n.filter(function (q) { return q.id === id; })[0];
    if (!x) return V.notlar();
    var i = n.indexOf(x);
    return ust('Not', esc(x.t), ok('#/notlar', -1), '<button class="dugme" data-notsil="' + id + '">Notu sil</button>') +
      kutu('', '<input class="satir" style="font-size:18px;font-weight:500" data-not="' + i + '" data-f="b" value="' + esc(x.b) + '" placeholder="Başlık">' +
        '<textarea class="cizgili" style="min-height:60vh" data-not="' + i + '" data-f="m" placeholder="Yazmaya başla…">' + esc(x.m) + '</textarea>');
  };

  // Ayarlar
  V.ayarlar = function () {
    var y = plYili(), tema = al('ayar:tema') || 'lavanta';
    var h = ust('Ayarlar');
    h += '<div class="yayilim"><div class="sutun">';
    h += kutu('Renk', '<div class="temalar">' + Object.keys(TEMALAR).map(function (t) {
      return '<button class="' + (t === tema ? 'sec' : '') + '" data-tema="' + t + '" style="background:' + TEMALAR[t][0] + '" title="' + t + '" aria-label="' + t + '"></button>';
    }).join('') + '</div>');
    h += kutu('Planlayıcı yılı', '<div class="dugmeler" style="align-items:center"><button class="ok" data-yil="-1">‹</button><b style="font-size:22px;padding:0 10px">' + y + '</b><button class="ok" data-yil="1">›</button></div><p class="ipucu">Yıl değişince yan sekmelerdeki aylar o yıla gider. Eski yılın yazdıkların silinmez.</p>');
    h += kutu('Ana ekrana ekle', '<p class="ipucu"><b>iPhone / iPad:</b> Safari’de Paylaş › <i>Ana Ekrana Ekle</i><br><b>Android:</b> Chrome menüsü (⋮) › <i>Uygulamayı yükle</i><br><b>Bilgisayar:</b> adres çubuğundaki yükle simgesi<br>Bir kez açıldıktan sonra internetsiz de çalışır.</p>');
    h += '</div><div class="sutun">';
    var boyut = (JSON.stringify(D).length / 1024).toFixed(1);
    h += kutu('Yedek', '<p class="ipucu">Yazdıkların yalnızca bu cihazda duruyor (' + boyut + ' KB). Telefon değiştirirken ya da tarayıcı verisini silmeden önce yedek al.</p><div class="dugmeler"><button class="dugme dolu" data-yedekal>Yedeği indir</button><label class="dugme">Yedeği yükle<input type="file" accept=".json,application/json" data-yedekyukle hidden></label></div>');
    h += kutu('Yazdırılabilir PDF', '<p class="ipucu">GoodNotes ya da Notability’de kalemle yazmak istersen hazır 2027 PDF planlayıcıyı da indirebilirsin:</p><div class="dugmeler">' +
      Object.keys(TEMALAR).map(function (t) { return '<a class="dugme kucuk" href="pdf/planlayici-2027-' + t + '.pdf" download>' + t + '</a>'; }).join('') + '</div>');
    h += kutu('Tümünü sil', '<p class="ipucu">Bu cihazdaki bütün planlayıcı yazılarını siler. Geri alınamaz.</p><button class="dugme" data-hepsinisil style="color:#C86464">Her şeyi sil</button>');
    h += '<p class="ipucu" style="text-align:center">Planlayıcı ' + SURUM + ' · hesap yok, sunucu yok, takip yok</p>';
    h += '</div></div>';
    return h;
  };

  // ------------------------------------------------------------------ sekmeler
  function sekmeler(yol, arg) {
    var y = plYili(), aktifAy = null;
    if (/^(ay|aliskanlik|butce)$/.test(yol) && arg) aktifAy = arg;
    if (yol === 'gun' && arg) aktifAy = arg.slice(0, 7);
    if (yol === 'hafta' && arg) aktifAy = iso(ekle(coz(arg), 3)).slice(0, 7);
    var sag = '<a class="sekme ana" href="#/" aria-label="İçindekiler">≡</a>';
    for (var m = 1; m <= 12; m++) {
      var k = ym(y, m);
      sag += '<a class="sekme' + (aktifAy === k ? ' aktif' : '') + '" href="#/ay/' + k + '" style="background:' + ayRenk(m) + '">' + AY_KISA[m - 1] + '</a>';
    }
    document.getElementById('sag').innerHTML = sag;
    var b = bugun();
    var SOL = [['Bugün', '#/gun/' + iso(b), 'gun'], [String(y), '#/yil', 'yil'], ['Hedefler', '#/hedefler', 'hedefler'],
      ['Alışkanlık', '#/aliskanlik/' + (b.getFullYear() === y ? ym(y, b.getMonth() + 1) : ym(y, 1)), 'aliskanlik'],
      ['Ruh hali', '#/ruhhali', 'ruhhali'], ['Finans', '#/finans', 'finans'], ['Sağlık', '#/saglik', 'saglik'],
      ['Listeler', '#/liste/film', 'liste'], ['Notlar', '#/notlar', 'notlar'], ['Ayarlar', '#/ayarlar', 'ayarlar']];
    var renk = ['#D6C2EC', '#CDBDF2', '#BCC8F5', '#B5DAF2', '#B3E4DF', '#C2E6C4', '#E2EDB3', '#F6E2A6', '#F7CFA8', '#F1B5C8'];
    var esle = { not: 'notlar', butce: 'finans', vizyon: 'hedefler', ozel: 'yil' };
    var akt = esle[yol] || yol;
    if (yol === 'gun' && arg && arg !== iso(b)) akt = '';
    document.getElementById('sol').innerHTML = SOL.map(function (s, i) {
      return '<a class="sekme' + (akt === s[2] ? ' aktif' : '') + '" href="' + s[1] + '" style="background:' + renk[i] + '">' + s[0] + '</a>';
    }).join('');
  }

  // ------------------------------------------------------------------ yönlendirme
  var sonYol = '';
  function goster(korunsun) {
    var h = location.hash.replace(/^#\/?/, ''), p = h.split('/'), yol = p[0] || 'ana', arg = p.slice(1).join('/');
    if (!V[yol]) yol = 'ana';
    var sy = window.scrollY;
    hesapla = null;
    var main = document.getElementById('sayfa');
    main.innerHTML = V[yol](arg);
    if (hesapla) hesapla();
    sekmeler(yol, arg);
    if (korunsun) window.scrollTo(0, sy);
    else if (h !== sonYol) window.scrollTo(0, 0);
    sonYol = h;
    var ad = { ana: 'Planlayıcı', gun: 'Gün', hafta: 'Hafta', ay: 'Ay', yil: 'Yıl' }[yol] || 'Planlayıcı';
    document.title = ad === 'Planlayıcı' ? 'Planlayıcı' : ad + ' · Planlayıcı';
  }
  window.addEventListener('hashchange', function () { goster(false); });

  function temaUygula() {
    var t = TEMALAR[al('ayar:tema')] || TEMALAR.lavanta, r = document.documentElement.style;
    r.setProperty('--ana', t[0]); r.setProperty('--acik', t[1]);
    var mt = document.querySelector('meta[name=theme-color]'); if (mt) mt.content = t[1];
  }

  function bildir(s) {
    var b = document.getElementById('bildirim');
    b.textContent = s; b.classList.add('gor');
    clearTimeout(bildir.z); bildir.z = setTimeout(function () { b.classList.remove('gor'); }, 2200);
  }

  // ------------------------------------------------------------------ olaylar
  document.addEventListener('input', function (e) {
    var el = e.target;
    if (el.dataset.k) {
      if (el.type === 'checkbox') {
        koy(el.dataset.k, el.checked);
        var row = el.closest('.chk'); if (row) row.classList.toggle('bitti', el.checked);
      } else koy(el.dataset.k, el.value);
      if (el.dataset.k === 'ayar:isim') return;
    } else if (el.dataset.l) {
      var l = al(el.dataset.l) || [], r = l[+el.dataset.i];
      if (r) { r[el.dataset.f] = el.type === 'checkbox' ? el.checked : el.value; koy(el.dataset.l, l); }
    } else if (el.dataset.not != null) {
      var n = al('notlar') || [], x = n[+el.dataset.not];
      if (x) { x[el.dataset.f] = el.value; koy('notlar', n); }
    } else if (el.dataset.yedekyukle != null && el.files && el.files[0]) {
      var fr = new FileReader();
      fr.onload = function () {
        try {
          var v = JSON.parse(fr.result);
          if (!v || typeof v !== 'object' || Array.isArray(v)) throw 0;
          if (!confirm('Yedek yüklensin mi? Bu cihazdaki mevcut yazıların yerine yedektekiler gelir.')) return;
          D = v; kaydet(); temaUygula(); goster(true); bildir('Yedek yüklendi');
        } catch (err) { bildir('Bu dosya planlayıcı yedeği değil'); }
      };
      fr.readAsText(el.files[0]);
      return;
    }
    if (hesapla) hesapla();
  });
  document.addEventListener('change', function (e) { if (e.target.tagName === 'SELECT' && e.target.dataset.l) { e.target.dispatchEvent(new Event('input', { bubbles: true })); } });

  document.addEventListener('click', function (e) {
    var el = e.target.closest('button, [data-tog]');
    if (!el) return;
    var d = el.dataset;
    if (d.tog) {
      var on = !al(d.tog); koy(d.tog, on); el.classList.toggle('on', on); if (hesapla) hesapla(); return;
    }
    if (d.set) { koy(d.set, al(d.set) === +d.val ? null : +d.val); goster(true); return; }
    if (d.su) { var c = al(d.su) || 0; koy(d.su, c >= +d.val ? +d.val - 1 : +d.val); goster(true); return; }
    if (d.yildiz) {
      var l = al(d.l) || [], r = l[+d.i]; if (!r) return;
      r[d.f] = r[d.f] === +d.yildiz ? 0 : +d.yildiz; koy(d.l, l); goster(true); return;
    }
    if (d.ekle) {
      var li = al(d.ekle) || []; li.push({}); koy(d.ekle, li); goster(true);
      var sat = document.querySelectorAll('[data-liste="' + d.ekle + '"] .lsat'), son = sat[sat.length - 1];
      if (son) { var f = son.querySelector('input:not([type=checkbox]):not([type=date])'); if (f) f.focus(); }
      return;
    }
    if (d.sil != null && d.l) {
      var ls = al(d.l) || [], rr = ls[+d.sil];
      var dolu = rr && Object.keys(rr).some(function (k) { return rr[k]; });
      if (dolu && !confirm('Bu satır silinsin mi?')) return;
      ls.splice(+d.sil, 1); koy(d.l, ls.length ? ls : null); goster(true); return;
    }
    if (d.yil) { koy('ayar:yil', plYili() + +d.yil); goster(true); return; }
    if (d.tema) { koy('ayar:tema', d.tema); temaUygula(); goster(true); return; }
    if (d.yeninot != null) {
      var n = al('notlar') || [], id = Date.now().toString(36), b = new Date();
      n.push({ id: id, b: '', m: '', t: uzunTarih(b) }); koy('notlar', n); location.hash = '#/not/' + id; return;
    }
    if (d.notsil) {
      if (!confirm('Not silinsin mi?')) return;
      koy('notlar', (al('notlar') || []).filter(function (q) { return q.id !== d.notsil; })); location.hash = '#/notlar'; return;
    }
    if (d.yedekal != null) {
      kaydet();
      var blob = new Blob([JSON.stringify(D, null, 1)], { type: 'application/json' });
      var a = document.createElement('a'); a.href = URL.createObjectURL(blob);
      a.download = 'planlayici-yedek-' + iso(new Date()) + '.json'; document.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
      bildir('Yedek indirildi'); return;
    }
    if (d.hepsinisil != null) {
      if (!confirm('Bütün planlayıcı yazıları silinsin mi? Geri alınamaz.')) return;
      if (!confirm('Emin misin? Önce yedek almanı öneririm.')) return;
      D = {}; kaydet(); temaUygula(); goster(true); bildir('Her şey silindi'); return;
    }
  });

  // klavye: sol/sağ ok ile önceki/sonraki (yazı alanında değilken)
  document.addEventListener('keydown', function (e) {
    if (/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName) || e.metaKey || e.ctrlKey) return;
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
    var oklar = document.querySelectorAll('#sayfa a.ok');
    var hedef = e.key === 'ArrowLeft' ? oklar[0] : oklar[oklar.length - 1];
    if (hedef && oklar.length >= 2) location.hash = hedef.getAttribute('href');
  });

  temaUygula();
  goster(false);

  if ('serviceWorker' in navigator && location.protocol !== 'file:') {
    navigator.serviceWorker.register('sw.js').catch(function () {});
  }
})();
