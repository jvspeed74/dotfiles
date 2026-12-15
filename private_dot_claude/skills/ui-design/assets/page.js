// Page behaviour. Put STACK in <head> (it labels .stack table cells for the phone layout as rows arrive);
// put the NAV block inside the page's last <script>, in a { } block.

// STACK
new MutationObserver(()=>{for(const c of document.querySelectorAll('.stack td:not([data-l])')){let i=0,p=c;
  while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}})
  .observe(document,{childList:true,subtree:true});

// NAV: marks the top-bar link of the section in view (aria-current, styled as accent plus a 2 px underline).
const links=new Map([...document.querySelectorAll(".topbar a")].map(a=>[a.getAttribute("href").slice(1),a]));
const io=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;
  links.forEach(a=>a.removeAttribute("aria-current"));links.get(e.target.id)?.setAttribute("aria-current","true")}),{rootMargin:"-45% 0px -50% 0px"});
document.querySelectorAll("section[id]").forEach(s=>io.observe(s));
