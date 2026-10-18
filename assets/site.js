(function(){
'use strict';

var WHATSAPP = '905301213551';

// 1) Mobil menü
var menuToggle = document.getElementById('menuToggle');
var navMenu = document.getElementById('navMenu');
if (menuToggle && navMenu) {
  menuToggle.addEventListener('click', function(){
    var open = navMenu.classList.toggle('active');
    menuToggle.classList.toggle('active', open);
    menuToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  navMenu.querySelectorAll('.nav-link').forEach(function(link){
    link.addEventListener('click', function(){
      menuToggle.classList.remove('active');
      navMenu.classList.remove('active');
      menuToggle.setAttribute('aria-expanded', 'false');
    });
  });
}

// 2) Yumuşak kaydırma
document.querySelectorAll('a[href^="#"]').forEach(function(anchor){
  anchor.addEventListener('click', function(e){
    var href = this.getAttribute('href');
    if (href.length <= 1) return;
    var target = document.querySelector(href);
    if (!target) return;
    e.preventDefault();
    var top = target.getBoundingClientRect().top + window.pageYOffset - 80;
    window.scrollTo({top: top, behavior: 'smooth'});
  });
});

// 3) Bölge sekmeleri
var tabs = document.querySelectorAll('.district-tab');
var contents = document.querySelectorAll('.district-content');
tabs.forEach(function(tab){
  tab.addEventListener('click', function(){
    var id = tab.getAttribute('data-tab');
    tabs.forEach(function(t){ t.classList.remove('active'); t.setAttribute('aria-selected','false'); });
    contents.forEach(function(c){ c.classList.remove('active'); });
    tab.classList.add('active');
    tab.setAttribute('aria-selected','true');
    var target = document.getElementById('tab-' + id);
    if (target) target.classList.add('active');
  });
});

// 4) SSS akordeon
document.querySelectorAll('.faq-question').forEach(function(q){
  q.addEventListener('click', function(){
    var item = q.parentElement;
    var wasActive = item.classList.contains('active');
    document.querySelectorAll('.faq-item').forEach(function(i){
      i.classList.remove('active');
      var btn = i.querySelector('.faq-question');
      if (btn) btn.setAttribute('aria-expanded','false');
    });
    if (!wasActive) {
      item.classList.add('active');
      q.setAttribute('aria-expanded','true');
    }
  });
});

// 5) Sayaç animasyonu
function animateCount(el) {
  var target = parseInt(el.getAttribute('data-count'), 10);
  if (isNaN(target)) return;
  if (target === 0) { el.textContent = '0'; return; }
  var duration = 1800;
  var start = performance.now();
  function step(now){
    var progress = Math.min((now - start) / duration, 1);
    var eased = 1 - Math.pow(1 - progress, 3);
    el.textContent = Math.floor(eased * target).toLocaleString('tr-TR');
    if (progress < 1) requestAnimationFrame(step);
    else el.textContent = target.toLocaleString('tr-TR') + (target >= 100 ? '+' : '');
  }
  requestAnimationFrame(step);
}

// 6) Görünüme girince animasyon + sayaç
var observer = new IntersectionObserver(function(entries){
  entries.forEach(function(entry){
    if (!entry.isIntersecting) return;
    entry.target.classList.add('in-view');
    // Her sayaç yalnızca KENDİSİ göründüğünde başlar. Bölüm (.section) üzerinden
    // içerideki sayaçları tetiklemek, uzun bölümlerde rakamın daha ekrana
    // girmeden sayıp bitmesine yol açıyordu.
    if (entry.target.hasAttribute('data-count') && !entry.target.dataset.counted) {
      entry.target.dataset.counted = '1';
      animateCount(entry.target);
    }
  });
}, { threshold: 0.15, rootMargin: '0px 0px -50px 0px' });

document.querySelectorAll('.reveal, .reveal-left, .reveal-right, .reveal-scale, [data-count], .section').forEach(function(el){
  observer.observe(el);
});

// 7) Hero parçacıkları
var particlesContainer = document.getElementById('heroParticles');
if (particlesContainer) {
  for (var i = 0; i < 20; i++) {
    var p = document.createElement('div');
    p.className = 'particle';
    var size = Math.random() * 6 + 2;
    p.style.width = size + 'px';
    p.style.height = size + 'px';
    p.style.left = Math.random() * 100 + '%';
    var dur = Math.random() * 10 + 8;
    p.style.animationDuration = dur + 's';
    // Negatif gecikme: nokta döngüsünün rastgele bir anından "devam ediyormuş"
    // gibi başlar, böylece ilk karede hepsi ekrana dağılmış olarak görünür.
    p.style.animationDelay = '-' + (Math.random() * dur).toFixed(2) + 's';
    p.style.opacity = Math.random() * 0.6 + 0.3;
    particlesContainer.appendChild(p);
  }
}

// 8) Lightbox
var lightbox = document.getElementById('lightbox');
var lightboxImg = document.getElementById('lightboxImg');
var lightboxClose = document.getElementById('lightboxClose');
var lightboxTitle = document.getElementById('lightboxTitle');
function closeLightbox(){
  if (lightbox) lightbox.classList.remove('active');
  document.body.style.overflow = '';
}
document.querySelectorAll('.gallery-item').forEach(function(item){
  item.addEventListener('click', function(){
    var src = item.getAttribute('data-img');
    if (!src || !lightboxImg || !lightbox) return;
    lightboxImg.src = src;
    var img = item.querySelector('img');
    lightboxImg.alt = img ? img.alt : '';
    var caption = item.querySelector('.gallery-caption h4');
    if (lightboxTitle) lightboxTitle.textContent = caption ? caption.textContent : 'Hurda Alımı';
    lightbox.classList.add('active');
    document.body.style.overflow = 'hidden';
  });
});
if (lightboxClose) lightboxClose.addEventListener('click', closeLightbox);
if (lightbox) lightbox.addEventListener('click', function(e){
  if (e.target === lightbox) closeLightbox();
});
document.addEventListener('keydown', function(e){
  if (e.key === 'Escape') closeLightbox();
});

// 9) Tek scroll dinleyicisi: sticky header + yukarı çık + aktif menü
var header = document.getElementById('header');
var scrollTopBtn = document.getElementById('scrollTop');
var sections = document.querySelectorAll('section[id]');
var navLinks = document.querySelectorAll('.nav-link');
var ticking = false;

function onScroll(){
  var y = window.scrollY;
  if (header) header.classList.toggle('scrolled', y > 50);
  if (scrollTopBtn) scrollTopBtn.classList.toggle('visible', y > 600);
  var pos = y + 120;
  sections.forEach(function(section){
    var top = section.offsetTop;
    if (pos >= top && pos < top + section.offsetHeight) {
      var id = section.getAttribute('id');
      navLinks.forEach(function(l){ l.classList.remove('active-link'); });
      var active = document.querySelector('.nav-link[href="#' + id + '"]');
      if (active) active.classList.add('active-link');
    }
  });
  ticking = false;
}
window.addEventListener('scroll', function(){
  if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
}, {passive: true});

if (scrollTopBtn) {
  scrollTopBtn.addEventListener('click', function(){
    window.scrollTo({top: 0, behavior: 'smooth'});
  });
}

// 10) Çevrimiçi bildirimi - sayfanın yarısına inilince açılır
var toast = document.getElementById('onlineToast');
var otClose = document.getElementById('otClose');
if (toast) {
  var dismissed = false;
  try { dismissed = sessionStorage.getItem('otDismissed') === '1'; } catch (err) {}
  var shown = dismissed;

  function maybeShowToast(){
    if (shown) return;
    var scrollable = document.documentElement.scrollHeight - window.innerHeight;
    if (scrollable <= 0) return;
    if (window.scrollY / scrollable >= 0.5) {
      shown = true;
      toast.classList.add('show');
      document.body.classList.add('toast-open');
      window.removeEventListener('scroll', maybeShowToast);
    }
  }
  window.addEventListener('scroll', maybeShowToast, {passive: true});
  maybeShowToast();

  if (otClose) {
    otClose.addEventListener('click', function(){
      toast.classList.remove('show');
      document.body.classList.remove('toast-open');
      shown = true;
      try { sessionStorage.setItem('otDismissed', '1'); } catch (err) {}
    });
  }
}

// 11) İletişim formu -> WhatsApp mesajı
var form = document.getElementById('contactForm');
if (form) {
  form.addEventListener('submit', function(e){
    e.preventDefault();
    var d = new FormData(form);
    var text =
      'Merhaba, hurda alımı için bilgi almak istiyorum.\n\n' +
      'Ad Soyad: ' + (d.get('name') || '-') + '\n' +
      'Telefon: ' + (d.get('phone') || '-') + '\n' +
      'Bölge: ' + (d.get('district') || '-') + '\n' +
      'Hurda Cinsi: ' + (d.get('type') || '-') + '\n' +
      'Mesaj: ' + (d.get('message') || '-');
    window.open('https://wa.me/' + WHATSAPP + '?text=' + encodeURIComponent(text), '_blank', 'noopener');
  });
}

})();
