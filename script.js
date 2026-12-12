const scene = document.querySelector('.scene');
const motion = matchMedia('(prefers-reduced-motion: no-preference)');
let observer;
let pending = false;

function updateCover() {
  pending = false;
  const progress = Math.min(1, Math.max(0, scrollY / scene.offsetHeight));
  scene.style.setProperty('--scale', 1 - progress * .23);
  scene.style.setProperty('--opacity', 1 - progress ** 1.7);
}

function onScroll() {
  if (pending || scrollY > scene.offsetHeight + 100) return;
  pending = true;
  requestAnimationFrame(updateCover);
}

function configureMotion() {
  observer?.disconnect();
  removeEventListener('scroll', onScroll);
  removeEventListener('resize', updateCover);
  if (!motion.matches) return;
  updateCover();
  addEventListener('scroll', onScroll, {passive:true});
  addEventListener('resize', updateCover);
  observer = new IntersectionObserver(entries => {
    for (const {target, isIntersecting} of entries) {
      if (!isIntersecting) continue;
      target.classList.add(target.matches('img') ? 'unveil' : 'rise');
      observer.unobserve(target);
    }
  });
  document.querySelectorAll('h1 span, h2, .big-number, img[loading="lazy"]').forEach(el => observer.observe(el));
}

motion.addEventListener('change', configureMotion);
configureMotion();
