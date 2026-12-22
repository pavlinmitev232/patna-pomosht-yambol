(function(){
  // Mobile menu
  var b=document.querySelector('.burger'),n=document.querySelector('nav.main');
  if(b&&n){
    b.addEventListener('click',function(){
      var o=n.classList.toggle('open');
      b.setAttribute('aria-expanded',o);
    });
    n.querySelectorAll('a').forEach(function(a){
      a.addEventListener('click',function(){n.classList.remove('open');b.setAttribute('aria-expanded','false');});
    });
  }

  // Scroll progress bar, header shadow & desktop floating call pill
  var bar=document.querySelector('.scroll-bar'),hdr=document.querySelector('header.site'),fab=document.querySelector('.fab-call');
  function onScroll(){
    var y=window.scrollY||window.pageYOffset||0;
    if(hdr)hdr.classList.toggle('scrolled',y>16);
    if(fab){
      var nearEnd=(y+window.innerHeight)>(document.documentElement.scrollHeight-260);
      fab.classList.toggle('show',y>420&&!nearEnd);
    }
    if(bar){
      var h=document.documentElement.scrollHeight-window.innerHeight;
      bar.style.width=(h>0?Math.min(100,y/h*100):0)+'%';
    }
  }
  window.addEventListener('scroll',onScroll,{passive:true});
  onScroll();

  // Scroll-reveal animations (auto-tags cards, steps, features, reviews, gallery, splits)
  var revealSel='.card,.feat,.steps li,blockquote.rev,.gallery figure,.split>div,.stat,.contact-box';
  var nodes=Array.prototype.slice.call(document.querySelectorAll(revealSel));
  nodes.forEach(function(el){
    if(el.closest('.hero'))return;
    el.setAttribute('data-reveal','');
    var parent=el.parentElement;
    if(parent){
      var sibs=Array.prototype.slice.call(parent.children);
      var idx=sibs.indexOf(el);
      if(idx>0&&idx<8)el.style.setProperty('--d',(idx*70)+'ms');
    }
  });
  var reduced=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if('IntersectionObserver' in window&&!reduced){
    var io=new IntersectionObserver(function(entries){
      entries.forEach(function(e){
        if(e.isIntersecting){
          e.target.classList.add('in');
          io.unobserve(e.target);
        }
      });
    },{threshold:0.08,rootMargin:'0px 0px -30px 0px'});
    document.querySelectorAll('[data-reveal]').forEach(function(el){io.observe(el);});
  }else{
    document.querySelectorAll('[data-reveal]').forEach(function(el){el.classList.add('in');});
  }

  // Animated stats counters
  var counters=document.querySelectorAll('[data-count]');
  if(counters.length&&'IntersectionObserver' in window&&!reduced){
    var cio=new IntersectionObserver(function(entries){
      entries.forEach(function(e){
        if(!e.isIntersecting)return;
        var el=e.target,target=parseInt(el.getAttribute('data-count'),10),suffix=el.getAttribute('data-suffix')||'';
        var start=0,dur=900,t0=performance.now();
        function step(now){
          var p=Math.min(1,(now-t0)/dur);
          var ease=1-Math.pow(1-p,3);
          el.textContent=Math.round(start+(target-start)*ease)+suffix;
          if(p<1)requestAnimationFrame(step);
        }
        requestAnimationFrame(step);
        cio.unobserve(el);
      });
    },{threshold:0.3});
    counters.forEach(function(c){cio.observe(c);});
  }

  // Gallery lightbox
  var figs=Array.prototype.slice.call(document.querySelectorAll('.gallery figure'));
  if(figs.length){
    var lb=document.createElement('div');
    lb.className='lightbox';
    lb.setAttribute('role','dialog');
    lb.setAttribute('aria-modal','true');
    lb.setAttribute('aria-label','Преглед на снимка');
    lb.innerHTML='<button class="lb-btn lb-close" aria-label="Затвори">×</button><button class="lb-btn lb-prev" aria-label="Предишна">‹</button><div class="lightbox-inner"><img src="" alt=""><p></p></div><button class="lb-btn lb-next" aria-label="Следваща">›</button>';
    document.body.appendChild(lb);
    var lbImg=lb.querySelector('img'),lbCap=lb.querySelector('p'),cur=0;
    function show(i){
      cur=(i+figs.length)%figs.length;
      var img=figs[cur].querySelector('img'),cap=figs[cur].querySelector('figcaption');
      lbImg.src=img.currentSrc||img.src;
      lbImg.alt=img.alt||'';
      lbCap.textContent=cap?cap.textContent:'';
      lb.classList.add('open');
      document.body.style.overflow='hidden';
    }
    function close(){lb.classList.remove('open');document.body.style.overflow='';}
    figs.forEach(function(f,i){f.addEventListener('click',function(){show(i);});});
    lb.querySelector('.lb-close').addEventListener('click',close);
    lb.querySelector('.lb-prev').addEventListener('click',function(e){e.stopPropagation();show(cur-1);});
    lb.querySelector('.lb-next').addEventListener('click',function(e){e.stopPropagation();show(cur+1);});
    lb.addEventListener('click',function(e){if(e.target===lb)close();});
    document.addEventListener('keydown',function(e){
      if(!lb.classList.contains('open'))return;
      if(e.key==='Escape')close();
      else if(e.key==='ArrowLeft')show(cur-1);
      else if(e.key==='ArrowRight')show(cur+1);
    });
  }

  // Geolocation sender
  var PHONE='+359896920907';
  document.querySelectorAll('[data-loc]').forEach(function(btn){
    btn.addEventListener('click',function(){
      var box=btn.closest('.loc'),out=box.querySelector('.loc-out'),msg=box.querySelector('.loc-msg');
      if(!navigator.geolocation){msg.textContent='Телефонът не поддържа споделяне на локация. Обадете се на 0896 920 907.';return;}
      msg.textContent='Определяме местоположението ви…';
      navigator.geolocation.getCurrentPosition(function(p){
        var lat=p.coords.latitude.toFixed(6),lng=p.coords.longitude.toFixed(6);
        var t='Нуждая се от пътна помощ. Моята локация: https://maps.google.com/?q='+lat+','+lng;
        var e=encodeURIComponent(t);
        out.querySelector('.l-sms').href='sms:'+PHONE+'?body='+e;
        out.querySelector('.l-viber').href='viber://forward?text='+e;
        out.querySelector('.l-wa').href='https://wa.me/'+PHONE.replace('+','')+'?text='+e;
        out.classList.add('show');
        msg.textContent='Готово! Изберете как да ни изпратите локацията (точност ~'+Math.round(p.coords.accuracy)+' м).';
      },function(){msg.textContent='Не успяхме да определим локацията. Обадете се на 0896 920 907 и опишете къде се намирате.';},{enableHighAccuracy:true,timeout:15000});
    });
  });
})();
