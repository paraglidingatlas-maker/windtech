// Icaro 2000 mock-up: header state, mobile menu, reveal-on-scroll, sail colours
(() => {
  const hdr = document.querySelector('.hdr');
  const hero = document.querySelector('.hero');
  const setSolid = () => {
    const limit = hero ? hero.offsetHeight - 90 : 10;
    hdr.classList.toggle('solid', window.scrollY > limit);
  };
  setSolid();
  window.addEventListener('scroll', setSolid, { passive: true });

  const burger = document.querySelector('.burger');
  if (burger) burger.addEventListener('click', () => {
    const open = hdr.classList.toggle('open');
    burger.setAttribute('aria-expanded', open);
  });

  const els = document.querySelectorAll('.rv');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    els.forEach((el) => io.observe(el));
  } else els.forEach((el) => el.classList.add('in'));

  document.querySelectorAll('[data-sail]').forEach((wrap) => {
    const s1 = wrap.querySelectorAll('.s1'), s2 = wrap.querySelectorAll('.s2');
    wrap.querySelectorAll('.swatches button').forEach((b) => b.addEventListener('click', () => {
      wrap.querySelectorAll('.swatches button').forEach((x) => x.classList.remove('on'));
      b.classList.add('on');
      s1.forEach((p) => p.setAttribute('fill', b.dataset.a));
      s2.forEach((p) => p.setAttribute('fill', b.dataset.b));
    }));
  });
})();
