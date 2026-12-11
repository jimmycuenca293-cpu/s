(()=>{"use strict";
const norm=s=>s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[^a-z0-9]+/g," ").trim();
const q=document.getElementById("bq"),r=document.getElementById("br");let D=null;
async function cargar(){if(D)return D;try{D=await(await fetch("/sb-buscar.json")).json();D.forEach(x=>x.n=norm(x.t+" "+x.k))}catch(e){D=[]}return D}
async function buscar(){const v=norm(q.value);if(v.length<2){r.hidden=true;return}await cargar();
const t=v.split(" "),m=D.filter(x=>t.every(w=>x.n.includes(w))).slice(0,6);
r.innerHTML=m.length?m.map(x=>`<a href="${x.u}"><span>${x.t}</span><small>$${x.p.toLocaleString("es-CO")}</small></a>`).join(""):`<a href="/#catalogo"><span>No lo encontramos: mira los 3 filtros o escríbenos por WhatsApp</span></a>`;r.hidden=false}
if(q){q.addEventListener("focus",cargar);q.addEventListener("input",buscar);document.addEventListener("click",e=>{if(!e.target.closest("#buscador"))r.hidden=true})}
})();
(()=>{const b=document.getElementById("gb");if(!b)return;document.querySelectorAll(".th button").forEach(t=>t.addEventListener("click",()=>{b.src=t.dataset.g;document.querySelectorAll(".th button").forEach(x=>x.removeAttribute("aria-current"));t.setAttribute("aria-current","true")}))})();
(()=>{const t=document.getElementById("tabs");if(!t)return;
const bx=document.querySelector(".pg .bx");if(bx&&"IntersectionObserver"in window){new IntersectionObserver(e=>t.classList.toggle("on",!e[0].isIntersecting&&e[0].boundingClientRect.top<0),{rootMargin:"-70px 0px 0px 0px"}).observe(bx)}
const L=[...t.querySelectorAll(".tl a")],S=L.map(a=>document.querySelector(a.getAttribute("href")));
if("IntersectionObserver"in window){const o=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){L.forEach(a=>a.classList.toggle("on",a.getAttribute("href")==="#"+e.target.id))}}),{rootMargin:"-45% 0px -50% 0px"});S.forEach(s=>s&&o.observe(s))}
const w=document.getElementById("bigw");if(w){w.addEventListener("click",e=>{if(e.target.closest(".spin"))return;w.classList.toggle("zm")});w.addEventListener("pointermove",e=>{if(!w.classList.contains("zm"))return;const r=w.getBoundingClientRect(),i=w.querySelector("#gb");if(i)i.style.transformOrigin=((e.clientX-r.left)/r.width*100)+"% "+((e.clientY-r.top)/r.height*100)+"%"})}
const b=document.querySelector(".b360");if(b&&w){b.addEventListener("click",()=>{const n=+b.dataset.n,id=b.dataset.spin;let sp=w.querySelector(".spin");if(sp){sp.remove();b.textContent="Ver giro 360°";return}
w.classList.remove("zm");sp=document.createElement("div");sp.className="spin";sp.innerHTML='<img alt="Filtro girando" src="/img/giro/'+id+'/00.webp"><small>Arrastra para girarlo</small>';w.appendChild(sp);b.textContent="Ver fotos";
const im=sp.querySelector("img");for(let i=1;i<n;i++){const x=new Image;x.src="/img/giro/"+id+"/"+String(i).padStart(2,"0")+".webp"}
let f=0,x0=null;const go=d=>{f=((f+d)%n+n)%n;im.src="/img/giro/"+id+"/"+String(f).padStart(2,"0")+".webp"};
sp.addEventListener("pointerdown",e=>{x0=e.clientX;sp.setPointerCapture(e.pointerId)});sp.addEventListener("pointerup",()=>x0=null);
sp.addEventListener("pointermove",e=>{if(x0===null)return;const d=Math.trunc((e.clientX-x0)/9);if(d){go(-d);x0=e.clientX}})})}
})();
(()=>{const q=document.getElementById("ce"),r=document.getElementById("cr");if(!q)return;let D=null;
const norm=s=>s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[^a-z0-9]+/g," ").trim();
async function cargar(){if(D)return D;try{D=await(await fetch("/sb-envios.json")).json();D.forEach(x=>x.n=norm(x.t))}catch(e){D=[]}return D}
q.addEventListener("focus",cargar);q.addEventListener("input",async()=>{const v=norm(q.value);if(v.length<2){r.hidden=true;return}await cargar();
const sc=x=>{const nm=x.n.split(" ").length&&norm(x.t.split(",")[0]);return nm===v?0:nm.startsWith(v)?1:x.n.includes(" "+v)?2:3};
const m=D.filter(x=>x.n.includes(v)).sort((a,b)=>sc(a)-sc(b)||(b.p||0)-(a.p||0)).slice(0,8);
r.innerHTML=m.length?m.map(x=>`<a href="${x.u}"><span>${x.t}</span><small>${x.d?x.d+" días hábiles":""}</small></a>`).join(""):`<a href="/envios/"><span>No lo encontramos: escríbenos por WhatsApp</span></a>`;r.hidden=false});
document.addEventListener("click",e=>{if(!e.target.closest("#ciudad"))r.hidden=true})})();
document.querySelectorAll(".rcar").forEach(c=>{const t=c.querySelector(".rtrack"),m=()=>(t.querySelector(".rvw")?.offsetWidth||360)+16;
c.querySelector(".rp").addEventListener("click",()=>t.scrollBy({left:-m(),behavior:"smooth"}));c.querySelector(".rs2").addEventListener("click",()=>t.scrollBy({left:m(),behavior:"smooth"}));
t.addEventListener("keydown",e=>{if(e.key==="ArrowRight")t.scrollBy({left:m(),behavior:"smooth"});if(e.key==="ArrowLeft")t.scrollBy({left:-m(),behavior:"smooth"})})});

document.addEventListener("click",e=>{const b=e.target.closest(".rmas");if(!b)return;const f=b.closest(".rvw"),o=f.classList.toggle("open");b.textContent=o?"Leer menos":"Leer más";b.setAttribute("aria-expanded",o)});
