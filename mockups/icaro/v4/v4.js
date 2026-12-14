// Icaro concept v4: reveals, live wind tile, gallery arrows, story steps
(() => {
  const q = (s) => document.querySelector(s);
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
  document.querySelectorAll('.rv').forEach((el) => io.observe(el));

  if (q('[data-wspd]')) {
    const DIRS = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW'];
    fetch('https://api.open-meteo.com/v1/forecast?latitude=45.909&longitude=8.62&current=temperature_2m,wind_speed_10m,wind_direction_10m,wind_gusts_10m&wind_speed_unit=kmh&timezone=Europe%2FRome')
      .then((r) => { if (!r.ok) throw 0; return r.json(); })
      .then(({ current: c }) => {
        q('[data-wspd]').innerHTML = `${Math.round(c.wind_speed_10m)}<small>km/h</small>`;
        q('[data-wdir]').textContent = DIRS[Math.round(c.wind_direction_10m / 22.5) % 16];
        q('[data-wgst]').textContent = Math.round(c.wind_gusts_10m) + ' km/h';
        q('[data-wtmp]').textContent = Math.round(c.temperature_2m) + '°C';
      })
      .catch(() => { q('[data-wspd]').innerHTML = '<small style="margin:0">Live reading unavailable</small>'; });
  }

  const track = q('.gallery .track');
  if (track) document.querySelectorAll('.gallery [data-dir]').forEach((b) => b.addEventListener('click', () => {
    const f = track.querySelector('figure'); track.scrollBy({ left: Number(b.dataset.dir) * (f.offsetWidth + 20), behavior: 'smooth' });
  }));

  const story = q('.story');
  if (story) {
    const steps = story.querySelectorAll('.step'), dots = story.querySelectorAll('.dots i');
    const tick = () => {
      if (innerWidth <= 860) { window.__storyP = null; return; }
      const r = story.getBoundingClientRect(), total = story.offsetHeight - innerHeight;
      const p = Math.min(1, Math.max(0, -r.top / total));
      const i = Math.min(steps.length - 1, Math.floor(p * steps.length));
      steps.forEach((s, k) => s.classList.toggle('on', k === i)); dots.forEach((d, k) => d.classList.toggle('on', k === i));
      story.querySelectorAll('.photos img').forEach((im, k) => im.classList.toggle('on', k === i));
      window.__storyP = p;
    };
    addEventListener('scroll', tick, { passive: true }); addEventListener('resize', tick); tick();
  }
})();
