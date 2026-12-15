/* Shared by every page in guides/: where a visitor came from, the phone menu, the cookieless visit count, the founding price and the members' link.
   Copied from isa-rules.html on 15 Dec 2026. */
var V2SRC=(function(){var u,q=null,h="";try{u=new URLSearchParams(location.search);q=u.get("src")||u.get("utm_source")}catch(e){}if(!q){try{h=new URL(document.referrer).hostname.replace(/^www\./,"")}catch(e){}}var s=(q||(h&&!/(^|\.)myrobotisa\.com$/.test(h)?h:"")||"").replace(/[^\w.-]/g,"").slice(0,40);try{var o=sessionStorage.getItem("src");if(s&&(q||!o))sessionStorage.setItem("src",s);else if(o)s=o}catch(e){}return s||null;})();
(function(){
    var side=document.getElementById('side'), scrim=document.getElementById('scrim'), menu=document.getElementById('menubtn');
    function openMenu(){ side.classList.add('open'); scrim.classList.add('open'); menu.setAttribute('aria-expanded','true'); document.body.classList.add('menu-open'); var f1=side.querySelector('a'); if(f1) setTimeout(function(){ f1.focus(); },50); }
    function closeMenu(){ var was=side.classList.contains('open'); side.classList.remove('open'); scrim.classList.remove('open'); menu.setAttribute('aria-expanded','false'); document.body.classList.remove('menu-open'); if(was && side.contains(document.activeElement)) menu.focus(); }
    menu.addEventListener('click',function(){ side.classList.contains('open')?closeMenu():openMenu(); });
    scrim.addEventListener('click',closeMenu);
    side.addEventListener('click',function(e){ if(e.target.closest('a')) closeMenu(); });
})();
/* Visitor counter (21 Oct 2026): no cookies, nothing stored in the browser except an owner opt-out.
   Skipped for Do Not Track / Global Privacy Control, on previews, and after visiting with ?notrack=1. */
(function(){
  try {
    var q = new URLSearchParams(location.search);
    if (q.get("notrack") === "1") { localStorage.setItem("mri-notrack", "1"); return; }
    if (q.get("notrack") === "0") localStorage.removeItem("mri-notrack");
    if (localStorage.getItem("mri-notrack") === "1") return;
  } catch (e) {}
  if (navigator.doNotTrack === "1" || navigator.globalPrivacyControl === true) return;
  if (!/(^|\.)myrobotisa\.com$/.test(location.hostname)) return;
  var q2 = new URLSearchParams(location.search);
  var body = JSON.stringify({p: location.pathname, s: q2.get("src") || q2.get("utm_source") || "", r: document.referrer || ""});
  try { fetch("https://vxnestmhtjotidhzzqbo.supabase.co/functions/v1/site-track", {method: "POST", headers: {"content-type": "text/plain"}, body: body, keepalive: true, mode: "cors", credentials: "omit"}).catch(function () {}); } catch (e) {}
})();
// Founding price, automatically: ask how many of the 100 founding places have sold (counts only, no personal data).
// At 100 sold every price line switches to £199 by itself; once sales open and 75 or fewer are left, "X of 100
// founding places left" shows (20 Nov 2026, Amit: a count of 100 of 100 left reads as if nobody has bought).
(function(){
  if (!/myrobotisa\.com$/.test(location.hostname) && !/[?&](pricetest|livetest)=/.test(location.search)) return;
  var test = (location.search.match(/[?&]pricetest=(\d+)/) || [])[1];
  var liveTest = /[?&]livetest=1/.test(location.search);
  function apply(st){
    if (!st) return;
    var gone = st.left <= 0, live = st.sales_open || liveTest;
    // go-live day: the header badge changes from "Launching January 2027" to "We're live" by itself
    document.querySelectorAll("[data-launch]").forEach(function(e){ e.hidden = live; });
    document.querySelectorAll("[data-live]").forEach(function(e){ e.hidden = !live; });
    // after the founding 100: an approved £199 version of a clip replaces the £99 one (only where one is set)
    if (gone) document.querySelectorAll("video[data-std-src]").forEach(function(v){
      var src = v.querySelector("source"); if (!src || src.getAttribute("src") === v.dataset.stdSrc) return;
      src.setAttribute("src", v.dataset.stdSrc); if (v.dataset.stdPoster) v.setAttribute("poster", v.dataset.stdPoster); v.load();
    });
    document.querySelectorAll(".pf").forEach(function(e){ e.hidden = gone; });
    document.querySelectorAll(".ps").forEach(function(e){ e.hidden = !gone; });
    document.querySelectorAll("[data-places]").forEach(function(e){
      if (st.sales_open && !gone && st.left <= 75) { e.textContent = st.left === 1 ? "Last founding place left at £99" : "Only " + st.left + " of " + st.total + " founding places left"; e.hidden = false; }
      else e.hidden = true;
    });
  }
  if (test !== undefined || liveTest) { var n = +(test || 0); apply({ total: 100, sold: n, left: Math.max(0, 100 - n), sales_open: n > 0 || liveTest }); return; }
  fetch("https://vxnestmhtjotidhzzqbo.supabase.co/rest/v1/rpc/founding_status", { method: "POST",
    headers: { apikey: "sb_publishable_hjvkAbVw82CKg2rdDZgVcw_XUDbmerV", "Content-Type": "application/json" }, body: "{}" })
    .then(function(r){ return r.ok ? r.json() : null; }).then(apply).catch(function(){});
})();
// 22 Oct 2026: signed-in members see "Members area" instead of "Log in" in the header (the side menu stays the site's; Amit, 23 Oct).
(function(){try{var s=JSON.parse(localStorage.getItem("mri-members-session")||"null");if(!s||!s.access_token)return;
var l=document.querySelector("a.login");if(l){l.href=l.getAttribute("href").replace(/members\/.*/,"members/#home");l.textContent="Members area";}document.querySelectorAll("[data-guest]").forEach(function(x){x.style.display="none";});document.querySelectorAll("[data-member]").forEach(function(x){x.hidden=false;});document.querySelectorAll("footer a[href$='members/']").forEach(function(x){if(x.textContent==="Member log in"){x.textContent="Members area";x.href="members/#home";}});}catch(e){}})();
