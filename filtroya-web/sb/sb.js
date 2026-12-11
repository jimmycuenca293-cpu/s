(()=>{"use strict";
const norm=s=>s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[^a-z0-9]+/g," ").trim();
const q=document.getElementById("bq"),r=document.getElementById("br");let D=null;
async function cargar(){if(D)return D;try{D=await(await fetch("/sb-buscar.json")).json();D.forEach(x=>x.n=norm(x.t+" "+x.k))}catch(e){D=[]}return D}
async function buscar(){const v=norm(q.value);if(v.length<2){r.hidden=true;return}await cargar();
const t=v.split(" "),m=D.filter(x=>t.every(w=>x.n.includes(w))).slice(0,6);
r.innerHTML=m.length?m.map(x=>`<a href="${x.u}"><span>${x.t}</span><small>$${x.p.toLocaleString("es-CO")}</small></a>`).join(""):`<a href="/#catalogo"><span>No lo encontramos: mira los 4 filtros o escríbenos por WhatsApp</span></a>`;r.hidden=false}
if(q){q.addEventListener("focus",cargar);q.addEventListener("input",buscar);document.addEventListener("click",e=>{if(!e.target.closest("#buscador"))r.hidden=true})}
})();
(()=>{const b=document.getElementById("gb");if(!b)return;document.querySelectorAll(".th button").forEach(t=>t.addEventListener("click",()=>{b.src=t.dataset.g;document.querySelectorAll(".th button").forEach(x=>x.removeAttribute("aria-current"));t.setAttribute("aria-current","true")}))})();
