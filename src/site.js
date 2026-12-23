(function(){
  var b=document.querySelector('.burger'),n=document.getElementById('nav');
  if(b&&n){b.addEventListener('click',function(){var o=n.classList.toggle('open');b.setAttribute('aria-expanded',o)});
    n.addEventListener('click',function(e){if(e.target.closest('a')){n.classList.remove('open');b.setAttribute('aria-expanded','false')}});
    document.addEventListener('keydown',function(e){if(e.key==='Escape'&&n.classList.contains('open')){n.classList.remove('open');b.setAttribute('aria-expanded','false');b.focus()}});}
  document.querySelectorAll('.rc-track').forEach(function(t){
    var dots=t.parentNode.querySelectorAll('.dot');
    t.addEventListener('scroll',function(){var i=Math.round(t.scrollLeft/t.clientWidth);dots.forEach(function(d,j){d.classList.toggle('on',j===i)})},{passive:true});
  });
  var lb=document.getElementById('lb');if(!lb)return;
  var img=lb.querySelector('img'),cap=lb.querySelector('figcaption'),items=[],idx=0,last=null;
  function group(el){var g=el.closest('.g-grid,.rc-track');return g?Array.prototype.slice.call(g.querySelectorAll('[data-lb]')):[el]}
  function show(i){idx=(i+items.length)%items.length;var it=items[idx];img.src=it.getAttribute('data-lb');img.alt=it.getAttribute('data-cap');cap.textContent=it.getAttribute('data-cap')}
  function open(el){last=el;items=group(el);show(items.indexOf(el));lb.hidden=false;document.body.style.overflow='hidden';lb.querySelector('.lb-x').focus()}
  function close(){lb.hidden=true;document.body.style.overflow='';img.removeAttribute('src');if(last&&document.contains(last))last.focus({preventScroll:true})}
  function lbFocusables(){return Array.prototype.slice.call(lb.querySelectorAll('button:not([disabled]),a[href],[tabindex]:not([tabindex="-1"])')).filter(function(el){return el.offsetWidth||el.offsetHeight||el.getClientRects().length})}
  document.addEventListener('click',function(e){var t=e.target.closest('[data-lb]');if(t){e.preventDefault();open(t)}});
  lb.querySelector('.lb-x').onclick=close;lb.querySelector('.lb-p').onclick=function(){show(idx-1)};lb.querySelector('.lb-n').onclick=function(){show(idx+1)};
  lb.addEventListener('click',function(e){if(e.target===lb)close()});
  document.addEventListener('keydown',function(e){if(lb.hidden)return;if(e.key==='Tab'){var f=lbFocusables();if(f.length){var first=f[0],lastEl=f[f.length-1],a=document.activeElement;if(!lb.contains(a)){e.preventDefault();first.focus()}else if(e.shiftKey&&a===first){e.preventDefault();lastEl.focus()}else if(!e.shiftKey&&a===lastEl){e.preventDefault();first.focus()}}return}if(e.key==='Escape'){e.preventDefault();close();return}if(e.key==='ArrowLeft')show(idx-1);if(e.key==='ArrowRight')show(idx+1)});
  var sx=null;lb.addEventListener('touchstart',function(e){sx=e.touches[0].clientX},{passive:true});
  lb.addEventListener('touchend',function(e){if(sx===null)return;var dx=e.changedTouches[0].clientX-sx;if(Math.abs(dx)>40)show(idx+(dx<0?1:-1));sx=null});
  var mb=document.querySelector('.mbar'),vis={};
  if(mb&&'IntersectionObserver' in window){mb.classList.add('hide');var io=new IntersectionObserver(function(es){es.forEach(function(e){vis[e.target.className]=e.isIntersecting});var h=false;for(var k in vis)if(vis[k])h=true;mb.classList.toggle('hide',h)});
    document.querySelectorAll('.hero,.contact').forEach(function(el){io.observe(el)})}
})();
