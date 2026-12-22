/* Meta Pixel: page views + intent events (WhatsApp enquiry, community join, ebook checkout) */
(function(){
  if(window.fbq)return;
  !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
  fbq('init','4619491964991167'); fbq('track','PageView');
  document.addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('a[href]'); if(!a)return; var h=a.href;
    if(/wa\.me\//.test(h)) fbq('track','Lead',{content_name:(a.closest('[id^="t-"]')||{}).id||location.pathname});
    else if(/chat\.whatsapp\.com/.test(h)) fbq('trackCustom','JoinCommunity');
    else if(/superprofile\.bio/.test(h)) fbq('track','InitiateCheckout',{content_name:h.split('/').pop()});
    else if(/\.pdf$/.test(h)) fbq('track','ViewContent',{content_name:h.split('/').pop(),content_category:'free_guide'});
    else if(/youtube\.com|instagram\.com|x\.com|facebook\.com/.test(h)) fbq('trackCustom','SocialClick',{network:a.hostname});
  },true);
})();
/* Website layer: scroll reveals, counters, map links. */
(function(){
  var RM=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  function ready(f){document.readyState!=='loading'?f():document.addEventListener('DOMContentLoaded',f);}
  ready(function(){
    // reveal
    var els=document.querySelectorAll('.s section, .s .card:not(.tc), .tc, .stats>div');
    if('IntersectionObserver' in window && !RM){
      var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},{rootMargin:'0px 0px -8% 0px'});
      els.forEach(function(el,i){ if(el.getBoundingClientRect().top<innerHeight) return; el.classList.add('rv-i'); el.style.transitionDelay=(i%4)*60+'ms'; io.observe(el);});
    }
    // counters
    document.querySelectorAll('[data-count]').forEach(function(el){
      var n=+el.getAttribute('data-count'),suf=el.getAttribute('data-suf')||'';
      if(RM||!('IntersectionObserver' in window))return;
      var o=new IntersectionObserver(function(es){ if(!es[0].isIntersecting)return; o.disconnect(); var t0=performance.now();
        (function step(t){var p=Math.min(1,(t-t0)/1200),v=Math.round(n*(1-Math.pow(1-p,3)));el.textContent=v+(p===1?suf:'');if(p<1)requestAnimationFrame(step);})(t0);});
      o.observe(el);
    });
    // map pins -> tour cards
    document.querySelectorAll('.map .pin').forEach(function(p){
      p.addEventListener('click',function(e){
        var c=document.getElementById('t-'+p.getAttribute('data-t'));
        if(!c){ e.preventDefault(); location.href='Tours.html'; return; }
        e.preventDefault();
        document.querySelectorAll('.tc.on,.pin.on').forEach(function(x){x.classList.remove('on');});
        c.classList.add('on'); p.classList.add('on');
        var row=c.parentElement; row.scrollTo({left:c.offsetLeft-20,behavior:RM?'auto':'smooth'});
        c.scrollIntoView({block:'nearest',behavior:RM?'auto':'smooth'});
      });
    });
  });
})();
