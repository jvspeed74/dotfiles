// Run in the page (browser devtools, or the browser pane's javascript tool) after it has loaded.
// Reports what is RENDERED, not what the CSS asks for. Pass: fonts all "loaded"; families only Libre Franklin;
// sizes only the four scale steps (15, 17, section 22-28, display 32-44 px); lowContrast empty; overflowX false.
await document.fonts.ready;
const L=c=>{const m=c.match(/[\d.]+/g).map(Number);const a=m.length>3?m[3]:1;return [m.slice(0,3).map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4}).reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0),a]};
const bgOf=e=>{for(let n=e;n;n=n.parentElement){const c=getComputedStyle(n).backgroundColor;if(L(c)[1]>0)return c}return "rgb(255,255,255)"};
const ratio=(a,b)=>{const x=L(a)[0],y=L(b)[0];return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
const text=[...document.querySelectorAll("body *")].filter(e=>[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&e.getClientRects().length);
const fam={},size={},low=[];
for(const e of text){const s=getComputedStyle(e);fam[s.fontFamily]=(fam[s.fontFamily]||0)+1;size[s.fontSize]=(size[s.fontSize]||0)+1;
  if(e.closest("svg"))continue;const r=ratio(s.color,bgOf(e));if(r<4.5)low.push([e.textContent.trim().slice(0,40),r.toFixed(2)])}
({fonts:[...document.fonts].map(f=>`${f.family} ${f.weight} ${f.status}`),families:fam,sizes:size,lowContrast:low,
  overflowX:document.documentElement.scrollWidth>innerWidth,offPalette:[...document.querySelectorAll("[style]")].map(e=>e.getAttribute("style")).filter(s=>/#[0-9a-f]{3,6}\b|rgb\(/i.test(s))})
