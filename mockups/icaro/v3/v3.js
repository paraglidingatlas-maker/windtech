// Icaro 2000 concept v3: menu, gentle fades, helmet finder, wind board
(() => {
  const q = (s) => document.querySelector(s);
  const hdr = q('.hdr'), burger = q('.burger');
  burger.addEventListener('click', () => burger.setAttribute('aria-expanded', hdr.classList.toggle('open')));
  hdr.querySelectorAll('nav a').forEach((a) => a.addEventListener('click', () => hdr.classList.remove('open')));

  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -6% 0px' });
  document.querySelectorAll('.fade').forEach((el) => io.observe(el));

  /* helmet finder: models and certifications as listed on icaro-helmets.com */
  const SPORTS = {
    air:   { img: 'h-free', title: 'Free flight', text: 'Helmets for paragliding and hang gliding. Several models are dual-certified, so the same helmet is approved for skiing too.',
             models: [['Nerv', 'Free flight'], ['Nero', 'Free flight'], ['Hero', 'Free flight'], ['Divo', 'Free flight']], certs: '<b>Certification:</b> EN 966. Dual certification on selected models.' },
    snow:  { img: 'h-ski', title: 'Ski &amp; snow', text: 'Our dual-certified helmets are approved for air sports and for the slopes.',
             models: [['Dual-certified range', 'Flying and skiing']], certs: '<b>Certification:</b> dual, air sports and snow.' },
    sky:   { img: 'h-sky', title: 'Skydiving', text: 'The Sky Divo is our helmet for freefall.',
             models: [['Sky Divo', 'Skydiving']], certs: '<b>Certification:</b> EN 966.' },
    motor: { img: 'h-para', title: 'Motor &amp; ultralight', text: 'Helmets for paramotor and ultralight pilots, with headsets available. The Pro Copter is made for professional use.',
             models: [['Solar X', 'Paramotor'], ['Elmo TZ', 'Ultralight'], ['Rollbar-Plus', 'Ultralight'], ['Pro Copter', 'Professional']], certs: '<b>Options:</b> headsets and intercoms.' },
    water: { img: 'h-carbon', title: 'Water', text: 'Full-carbon helmets for jet sports and the sea, open or full face.',
             models: [['Carbon X jet', 'Open face'], ['Carbon X integral', 'Full face'], ['Oceano', 'Water sports']], certs: '<b>Shell:</b> full carbon.' },
    land:  { img: 'h-luge', title: 'Land', text: 'Eight models for street luge, downhill and skateboarding.',
             models: [['8 models', 'Street luge, downhill, skate']], certs: '<b>Certification:</b> dual on some models.' },
  };
  const img = q('[data-rimg]');
  const show = (k) => {
    const s = SPORTS[k];
    img.style.opacity = 0;
    setTimeout(() => { img.src = `img/${s.img}.jpg`; img.onload = () => (img.style.opacity = 1); }, 150);
    q('[data-rtitle]').innerHTML = s.title; q('[data-rtext]').innerHTML = s.text; q('[data-rcerts]').innerHTML = s.certs;
    q('[data-rmodels]').innerHTML = s.models.map(([m, u]) => `<tr><td>${m}</td><td>${u}</td></tr>`).join('');
  };
  document.querySelectorAll('[data-sport]').forEach((b) => b.addEventListener('click', () => {
    document.querySelectorAll('[data-sport]').forEach((x) => x.classList.toggle('on', x === b));
    show(b.dataset.sport);
  }));
  show('air');

  /* wind at the Icaro landing field, Laveno Mombello */
  const DIRS = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW'];
  const compass = (d) => DIRS[Math.round(d / 22.5) % 16];
  const status = (cls, txt) => { const el = q('[data-wstatus]'); el.className = 'status ' + cls; el.querySelector('span').textContent = txt; };
  const url = 'https://api.open-meteo.com/v1/forecast?latitude=45.909&longitude=8.62&current=temperature_2m,wind_speed_10m,wind_direction_10m,wind_gusts_10m&hourly=wind_speed_10m,wind_gusts_10m&forecast_hours=12&wind_speed_unit=kmh&timezone=Europe%2FRome';
  fetch(url).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).then((d) => {
    const c = d.current, sp = Math.round(c.wind_speed_10m), gu = Math.round(c.wind_gusts_10m);
    q('[data-wspd]').innerHTML = `${sp}<small>km/h</small>`;
    q('[data-wgst]').innerHTML = `${gu}<small>km/h</small>`;
    q('[data-wdir]').innerHTML = `${compass(c.wind_direction_10m)}<small>${Math.round(c.wind_direction_10m)}&deg;</small>`;
    q('[data-wtmp]').innerHTML = `${Math.round(c.temperature_2m)}<small>&deg;C</small>`;
    q('[data-needle]').style.transform = `rotate(${(c.wind_direction_10m + 180) % 360}deg)`;
    q('[data-wtime]').textContent = 'Updated at ' + c.time.slice(11, 16);
    if (sp <= 15 && gu <= 25) status('ok', 'Light wind at the field');
    else if (sp <= 25 && gu <= 35) status('warn', 'Moderate wind, experienced pilots only');
    else status('bad', 'Strong wind');
    const h = d.hourly, max = Math.max(30, ...h.wind_gusts_10m);
    q('[data-bars]').innerHTML = h.time.map((t, i) => {
      const w = h.wind_speed_10m[i], g = h.wind_gusts_10m[i], cls = w <= 15 ? '' : w <= 25 ? 'warn' : 'bad';
      return `<div title="${t.slice(11, 16)}: ${Math.round(w)} km/h, gusts ${Math.round(g)}"><span class="b ${cls}" style="height:${(w / max) * 82}%"></span><span class="g" style="bottom:${(g / max) * 82 + 15}%"></span><small>${t.slice(11, 13)}</small></div>`;
    }).join('');
  }).catch(() => {
    status('', 'The live reading is not available right now');
    q('[data-wtime]').textContent = '';
  });
})();
