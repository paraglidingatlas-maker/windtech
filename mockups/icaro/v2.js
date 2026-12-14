// Icaro 2000 concept v2: hero reveal, header, reveals, helmet finder, champions gallery, live wind
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const ease = (t) => 1 - Math.pow(1 - t, 3);

  /* header + mobile menu */
  const hdr = document.querySelector('.hdr');
  const burger = document.querySelector('.burger');
  burger.addEventListener('click', () => burger.setAttribute('aria-expanded', hdr.classList.toggle('open')));
  hdr.querySelectorAll('.nav a').forEach((a) => a.addEventListener('click', () => hdr.classList.remove('open')));

  /* hero: the word ICARO opens into the photo */
  const rev = document.querySelector('.reveal');
  const knock = rev.querySelector('.knock'), photo = rev.querySelector('.photo img');
  const shade = rev.querySelector('.shade'), copy = rev.querySelector('.copy');
  const intro = rev.querySelector('.intro'), tag = rev.querySelector('.tag');

  /* champions gallery */
  const hall = document.querySelector('.hall');
  const track = hall.querySelector('.track');
  const count = hall.querySelector('[data-count]');
  const figs = hall.querySelectorAll('figure');
  const wide = () => matchMedia('(min-width: 761px)').matches && !reduce;
  const sizeHall = () => {
    if (!wide()) { hall.style.height = ''; track.style.transform = ''; return; }
    const dist = track.scrollWidth - innerWidth;
    hall.style.height = (innerHeight + Math.max(0, dist)) + 'px';
  };

  const onScroll = () => {
    const y = scrollY;
    hdr.classList.toggle('solid', y > rev.offsetHeight - innerHeight - 40);
    if (!reduce) {
      const p = clamp(y / (rev.offsetHeight - innerHeight), 0, 1);
      const a = clamp(p / 0.42, 0, 1);                    // opening of the word
      knock.style.transform = `scale(${1 + Math.pow(a, 2.6) * 140})`;
      knock.style.opacity = 1 - clamp((p - 0.26) / 0.12, 0, 1);
      photo.style.transform = `scale(${1.25 - 0.25 * ease(clamp(p / 0.6, 0, 1))})`;
      intro.style.opacity = 1 - clamp(p / 0.12, 0, 1);
      const c = clamp((p - 0.5) / 0.25, 0, 1);
      shade.style.opacity = c; tag.style.opacity = c;
      copy.style.opacity = c; copy.style.transform = `translateY(${30 * (1 - c)}px)`;
    }
    if (wide()) {
      const top = hall.offsetTop, dist = track.scrollWidth - innerWidth;
      const hp = clamp((y - top) / Math.max(1, dist), 0, 1);
      track.style.transform = `translate3d(${-hp * dist}px,0,0)`;
      count.textContent = String(Math.min(figs.length, 1 + Math.round(hp * (figs.length - 1)))).padStart(2, '0') + ' / ' + String(figs.length).padStart(2, '0');
    }
  };
  let ticking = false;
  addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(() => { onScroll(); ticking = false; }); } }, { passive: true });
  addEventListener('resize', () => { sizeHall(); onScroll(); });
  addEventListener('load', () => { sizeHall(); onScroll(); });
  sizeHall(); onScroll();

  /* reveal on scroll */
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
  document.querySelectorAll('.rv').forEach((el) => io.observe(el));

  /* helmet finder — models and certifications as listed on icaro-helmets.com */
  const SPORTS = {
    air:   { img: 'h-free', kick: 'Paragliding &amp; hang gliding', title: 'Air sports', text: 'Light, quiet helmets for free flight, from the team that builds world-champion gliders. Several models are dual-certified, so one helmet covers flying and skiing.',
             models: [['Nerv', 'Free flight'], ['Nero', 'Free flight'], ['Hero', 'Free flight'], ['Divo', 'Free flight'], ['More models', 'Full air range']], certs: ['EN 966', 'Dual certification available', 'Made in Italy'] },
    snow:  { img: 'h-ski', kick: 'Ski &amp; snowboard', title: 'Snow', text: 'Dual-certified helmets that are approved for air sports and for the slopes. Fly in the morning, ski in the afternoon, same helmet.',
             models: [['Dual-certified range', 'Air + snow in one helmet']], certs: ['Dual certification', 'Made in Italy'] },
    sky:   { img: 'h-sky', kick: 'Skydiving', title: 'Sky Divo', text: 'Built for freefall, with the certification air sports need. The skydiving helmet in the Icaro range.',
             models: [['Sky Divo', 'Skydiving']], certs: ['EN 966', 'Made in Italy'] },
    motor: { img: 'h-para', kick: 'Paramotor &amp; ultralight', title: 'Motor &amp; ultralight', text: 'Helmets for powered flight, with room for headsets and intercoms. Icaro also makes the Pro Copter for professional pilots.',
             models: [['Solar X', 'Paramotor'], ['Elmo TZ', 'Ultralight'], ['Rollbar-Plus', 'Ultralight'], ['Pro Copter', 'Professional']], certs: ['Headsets available', 'Made in Italy'] },
    water: { img: 'h-carbon', kick: 'Water sports', title: 'Water', text: 'Full-carbon shells for jet sports and the sea, in open and full-face versions.',
             models: [['Carbon X jet', 'Open face'], ['Carbon X integral', 'Full face'], ['Oceano', 'Water']], certs: ['Full carbon', 'Made in Italy'] },
    land:  { img: 'h-luge', kick: 'Street luge &middot; downhill &middot; skate', title: 'Speed on land', text: 'Eight models for the fastest sports on wheels, some with dual certification.',
             models: [['8 models', 'Street luge, downhill, skateboarding']], certs: ['Dual certification on some models', 'Made in Italy'] },
  };
  const q = (s) => document.querySelector(s);
  const rimg = q('[data-rimg]');
  const show = (k) => {
    const s = SPORTS[k];
    rimg.style.opacity = 0;
    setTimeout(() => { rimg.src = `img/${s.img}.jpg`; rimg.onload = () => (rimg.style.opacity = 1); }, 180);
    q('[data-rkick]').innerHTML = s.kick; q('[data-rtitle]').innerHTML = s.title; q('[data-rtext]').innerHTML = s.text;
    q('[data-rmodels]').innerHTML = s.models.map(([m, d]) => `<a href="#"><b>${m}</b><span>${d}</span></a>`).join('');
    q('[data-rcerts]').innerHTML = s.certs.map((c) => `<span>${c}</span>`).join('');
  };
  document.querySelectorAll('[data-sport]').forEach((b) => b.addEventListener('click', () => {
    document.querySelectorAll('[data-sport]').forEach((x) => x.classList.toggle('on', x === b));
    show(b.dataset.sport);
  }));
  show('air');

  /* live wind at the Icaro landing field (Laveno Mombello) */
  const LAT = 45.909, LON = 8.62;
  const DIRS = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW'];
  const compass = (d) => DIRS[Math.round(d / 22.5) % 16];
  const setStatus = (cls, txt) => { const el = q('[data-wstatus]'); el.className = 'status ' + cls; el.querySelector('span').textContent = txt; };
  const url = `https://api.open-meteo.com/v1/forecast?latitude=${LAT}&longitude=${LON}&current=temperature_2m,wind_speed_10m,wind_direction_10m,wind_gusts_10m&hourly=wind_speed_10m,wind_gusts_10m&forecast_hours=12&wind_speed_unit=kmh&timezone=Europe%2FRome`;
  fetch(url).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).then((d) => {
    const c = d.current, sp = Math.round(c.wind_speed_10m), gu = Math.round(c.wind_gusts_10m);
    q('[data-wspd]').innerHTML = `${sp}<small>km/h</small>`;
    q('[data-wgst]').innerHTML = `${gu}<small>km/h</small>`;
    q('[data-wdir]').innerHTML = `${compass(c.wind_direction_10m)}<small>${Math.round(c.wind_direction_10m)}&deg;</small>`;
    q('[data-wtmp]').innerHTML = `${Math.round(c.temperature_2m)}<small>&deg;C</small>`;
    q('[data-needle]').style.transform = `rotate(${(c.wind_direction_10m + 180) % 360}deg)`;
    q('[data-wtime]').textContent = 'Updated ' + c.time.slice(11, 16) + ' local time';
    if (sp <= 15 && gu <= 25) setStatus('ok', 'Light wind');
    else if (sp <= 25 && gu <= 35) setStatus('warn', 'Moderate wind');
    else setStatus('bad', 'Strong wind');
    document.querySelector('[data-pill]').textContent = `${sp} km/h ${compass(c.wind_direction_10m)}`;
    const h = d.hourly, max = Math.max(30, ...h.wind_gusts_10m);
    q('[data-bars]').innerHTML = h.time.map((t, i) => {
      const w = h.wind_speed_10m[i], g = h.wind_gusts_10m[i];
      const col = w <= 15 ? 'var(--blue)' : w <= 25 ? 'var(--amber)' : 'var(--red)';
      return `<div title="${t.slice(11, 16)}: ${Math.round(w)} km/h, gusts ${Math.round(g)}"><span class="b" style="height:${(w / max) * 88}%;background:${col}"></span><span class="g" style="bottom:${(g / max) * 88 + 12}%"></span><small>${t.slice(11, 13)}</small></div>`;
    }).join('');
  }).catch(() => {
    setStatus('', 'Live data unavailable');
    q('[data-wtime]').textContent = 'Live wind data could not be loaded';
    document.querySelector('[data-pill]').textContent = 'wind';
  });
})();
