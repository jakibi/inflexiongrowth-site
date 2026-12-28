/* Inflexion Growth shared behaviour: sticky header, mobile menu, scroll reveals, hero tilt, FAQ height animation.
   Everything is optional. html.js (set by the inline head snippet) only hides content while this file works. */
(function(){
"use strict";
var d=document,root=d.documentElement;
var reduce=window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches;
var hasIO="IntersectionObserver" in window;
window.__sOK=true;
function all(sel,ctx){return Array.prototype.slice.call((ctx||d).querySelectorAll(sel));}
function safe(fn){try{fn();}catch(e){root.classList.remove("js");}}

/* ---- Header: stuck state + mobile sheet ---- */
function header(){
  var h=d.querySelector(".s-head");if(!h)return;
  var stuck=false;
  function onScroll(){var s=window.scrollY>8;if(s!==stuck){stuck=s;h.classList.toggle("is-stuck",s);}}
  window.addEventListener("scroll",onScroll,{passive:true});onScroll();
  var btn=h.querySelector(".s-menu"),sheet=h.querySelector(".s-sheet");if(!btn||!sheet)return;
  all("nav a",sheet).forEach(function(a,i){a.style.setProperty("--i",i);});
  var timer=0;
  function focusables(){return all("a,button",sheet).concat([btn]);}
  function open(){
    clearTimeout(timer);sheet.hidden=false;
    requestAnimationFrame(function(){requestAnimationFrame(function(){h.classList.add("is-open");});});
    btn.setAttribute("aria-expanded","true");btn.setAttribute("aria-label","Close menu");
    var first=sheet.querySelector("a");if(first)setTimeout(function(){first.focus({preventScroll:true});},60);
    d.addEventListener("keydown",onKey);d.addEventListener("click",onOutside,true);
  }
  function close(refocus){
    h.classList.remove("is-open");btn.setAttribute("aria-expanded","false");btn.setAttribute("aria-label","Open menu");
    d.removeEventListener("keydown",onKey);d.removeEventListener("click",onOutside,true);
    timer=setTimeout(function(){sheet.hidden=true;},reduce?0:380);
    if(refocus)btn.focus({preventScroll:true});
  }
  function onKey(e){
    if(e.key==="Escape"){e.preventDefault();close(true);return;}
    if(e.key==="Tab"){var f=focusables(),i=f.indexOf(d.activeElement);
      if(e.shiftKey&&i<=0){e.preventDefault();f[f.length-1].focus();}
      else if(!e.shiftKey&&i===f.length-1){e.preventDefault();f[0].focus();}}
  }
  function onOutside(e){if(!h.contains(e.target))close(false);}
  btn.addEventListener("click",function(){btn.getAttribute("aria-expanded")==="true"?close(false):open();});
  all("a",sheet).forEach(function(a){a.addEventListener("click",function(){close(false);});});
  window.addEventListener("resize",function(){if(window.innerWidth>900&&h.classList.contains("is-open"))close(false);});
}

/* ---- Scroll reveal: one utility for [data-rv] and legacy .reveal ---- */
/* Pages can list extra selectors in <body data-rv-auto="...">. Only elements below the fold get tagged,
   so nothing already on screen is ever hidden after first paint. */
function reveal(){
  var auto=d.body.getAttribute("data-rv-auto");
  if(auto&&root.classList.contains("js")){
    var vh=window.innerHeight;
    all(auto).forEach(function(el){if(!el.hasAttribute("data-rv")&&el.getBoundingClientRect().top>vh*0.9)el.setAttribute("data-rv","");});
  }
  var items=all("[data-rv],.reveal");
  function show(el){el.classList.add("is-in");if(el.classList.contains("reveal"))el.classList.add("in");}
  if(reduce||!hasIO||!root.classList.contains("js")){items.forEach(show);return;}
  var io=new IntersectionObserver(function(entries){
    var hit=entries.filter(function(e){return e.isIntersecting;}).sort(function(a,b){
      var A=a.boundingClientRect,B=b.boundingClientRect;return (A.top-B.top)||(A.left-B.left);});
    hit.forEach(function(e,i){
      var el=e.target,step=el.getAttribute("data-rv-step");
      var delay=step!==null?+step:Math.min(i,6)*70;
      el.style.setProperty("--d",delay+"ms");el.style.setProperty("--rd",delay/1000+"s");
      show(el);io.unobserve(el);
    });
  },{threshold:0.08,rootMargin:"0px 0px -6% 0px"});
  items.forEach(function(el){io.observe(el);});
  window.addEventListener("beforeprint",function(){items.forEach(show);});
}

/* ---- Hero visuals: pointer tilt (hover devices) + gentle scroll parallax ---- */
function tilt(){
  if(reduce)return;
  all("[data-tilt]").forEach(function(box){
    var t=box.querySelector(".s-tilt-t");if(!t)return;
    if(matchMedia("(hover:hover) and (pointer:fine)").matches){
      box.addEventListener("pointermove",function(e){var r=box.getBoundingClientRect();
        var x=Math.max(-.5,Math.min(.5,(e.clientX-r.left)/r.width-.5)),y=Math.max(-.5,Math.min(.5,(e.clientY-r.top)/r.height-.5));
        t.style.setProperty("--ry",(x*9).toFixed(2)+"deg");t.style.setProperty("--rx",(-y*7).toFixed(2)+"deg");});
      box.addEventListener("pointerleave",function(){t.style.setProperty("--rx","0deg");t.style.setProperty("--ry","0deg");});
    }
    var raf=0;
    function frame(){raf=0;var r=box.getBoundingClientRect();
      if(r.bottom<0||r.top>window.innerHeight)return;
      var c=(r.top+r.height/2-window.innerHeight/2)/window.innerHeight;
      t.style.setProperty("--py",(c*-28).toFixed(1)+"px");}
    window.addEventListener("scroll",function(){if(!raf)raf=requestAnimationFrame(frame);},{passive:true});frame();
  });
}

/* ---- FAQ: smooth height on every <details class="faq-item"> ---- */
function faq(){
  if(reduce||!root.animate)return;
  all("details.faq-item").forEach(function(el){
    var sum=el.querySelector("summary"),anim=null,isOpen=el.open;if(!sum)return;
    function finish(open){el.open=open;el.classList.remove("closing");el.style.height="";el.style.overflow="";anim=null;}
    sum.addEventListener("click",function(ev){
      ev.preventDefault();
      var start=el.offsetHeight;
      if(anim){anim.onfinish=null;anim.cancel();anim=null;}
      var opening=!isOpen;isOpen=opening;
      el.style.height="";el.style.overflow="hidden";
      var chrome=el.offsetHeight-el.clientHeight,end;
      if(opening){el.classList.remove("closing");el.open=true;end=el.scrollHeight+chrome;}
      else{el.classList.add("closing");end=sum.offsetHeight+chrome;}
      anim=el.animate({height:[start+"px",end+"px"]},{duration:opening?420:320,easing:"cubic-bezier(.22,1,.36,1)"});
      el.style.height=end+"px";
      anim.onfinish=function(){finish(opening);};
    });
  });
}

safe(header);safe(reveal);safe(tilt);safe(faq);
})();
