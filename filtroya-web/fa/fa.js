(()=>{"use strict";
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const norm=s=>s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[^a-z0-9]+/g," ").trim();
const WA="__WA__";
window.dataLayer=window.dataLayer||[];
/* ---- menú móvil ---- */
const bg=$("#bg"),nv=$("#nv");if(bg&&nv)bg.addEventListener("click",()=>nv.classList.toggle("on"));
/* ---- buscador ---- */
const q=$("#q"),res=$("#res"),qc=$("#qc");let D=null;
async function cargar(){if(D)return D;try{D=await(await fetch("/fa-buscar.json")).json();D.forEach(x=>x.n=norm(x.k+" "+x.t))}catch{D=[]}return D}
async function buscar(){if(!q)return;const v=norm(q.value);if(v.length<2){res.hidden=true;return}await cargar();
const t=v.split(" "),m=qc?qc.value:"";
const r=D.filter(x=>(!m||x.m===m||!x.m)&&t.every(w=>x.n.includes(w))).sort((a,b)=>(!b.p)-(!a.p)).slice(0,8);
res.innerHTML=r.length?r.map(x=>`<a href="${x.u}"><span>${x.t}</span><small>${x.p?"$"+x.p.toLocaleString("es-CO"):""}</small></a>`).join(""):`<a href="https://wa.me/${WA}?text=Hola%2C%20busco%20el%20filtro%20${encodeURIComponent(q.value)}"><span>No lo encuentro: escríbenos por WhatsApp</span></a>`;res.hidden=false}
if(q){q.addEventListener("focus",cargar);q.addEventListener("input",buscar);if(qc)qc.addEventListener("change",buscar);
const bf=$("#bf");if(bf)bf.addEventListener("submit",async e=>{e.preventDefault();await buscar();const a=$("a",res);if(a&&!res.hidden)location.href=a.href});
document.addEventListener("click",e=>{if(!e.target.closest(".bus"))res.hidden=true});
const u=new URLSearchParams(location.search).get("q");if(u){q.value=u;buscar()}}
/* ---- carrusel de portada ---- */
const car=$("#car");if(car){const tr=$(".tr",car),sl=$$(".sl",car),dots=$(".dots",car);let i=0,tm;
sl.forEach((_,k)=>{const d=document.createElement("i");d.addEventListener("click",()=>ir(k));dots.append(d)});
function ir(k){i=(k+sl.length)%sl.length;tr.scrollTo({left:sl[i].offsetLeft-tr.offsetLeft,behavior:"smooth"});marcar()}
function marcar(){$$("i",dots).forEach((d,k)=>d.classList.toggle("on",k===i))}
$(".nx",car).addEventListener("click",()=>{ir(i+1);auto()});$(".pv",car).addEventListener("click",()=>{ir(i-1);auto()});
tr.addEventListener("scroll",()=>{const k=Math.round(tr.scrollLeft/(sl[0].offsetWidth||1));if(k!==i){i=k;marcar()}},{passive:true});
function auto(){clearInterval(tm);tm=setInterval(()=>ir(i+1),6000)}marcar();auto();car.addEventListener("pointerdown",()=>clearInterval(tm))}
/* ---- buscador de filtro por marca y referencia ---- */
const ff=$("#ff");if(ff&&window.FA_F){const fm=$("#fm"),fr=$("#fr");
fm.addEventListener("change",()=>{const l=window.FA_F[fm.value]||[];fr.innerHTML='<option value="">2. Referencia</option>'+l.map(x=>`<option value="${x.u}">${x.n}</option>`).join("");fr.disabled=!l.length});
ff.addEventListener("submit",e=>{e.preventDefault();if(fr.value)location.href=fr.value;else fm.value?fr.focus():fm.focus()})}
/* ---- filtros y orden de los listados ---- */
const gr=$("[data-grid]"),fl=$("#fl");if(gr&&fl){const cards=$$(".pc",gr),orig=cards.slice();
function aplicar(){const sel={};$$("[data-f]",fl).forEach(c=>{if(c.checked)(sel[c.dataset.f]=sel[c.dataset.f]||[]).push(c.value)});
const mn=+($("[data-r=min]",fl).value||0),mx=+($("[data-r=max]",fl).value||1e9);let n=0;
cards.forEach(c=>{let ok=true;for(const k in sel){const v=k==="e"?(c.dataset.e==="1"?"1":"0"):c.dataset[k];if(!sel[k].includes(v))ok=false}
const p=+c.dataset.p;if(p<mn||p>mx)ok=false;c.hidden=!ok;if(ok)n++});
$("#cn").textContent=n;$("#nv0").hidden=n>0}
function ordenar(){const o=$("#ord").value;let l=orig.slice();
if(o==="pa")l.sort((a,b)=>a.dataset.p-b.dataset.p);if(o==="pd")l.sort((a,b)=>b.dataset.p-a.dataset.p);if(o==="na")l.sort((a,b)=>a.dataset.n.localeCompare(b.dataset.n,"es"));
l.forEach(c=>gr.append(c))}
fl.addEventListener("input",aplicar);const fb=$("#fb");if(fb)fb.addEventListener("click",()=>fl.classList.toggle("on"));$("#ord").addEventListener("change",ordenar);
const lim=e=>{e.preventDefault();$$("[data-f]",fl).forEach(c=>c.checked=false);$$("[data-r]",fl).forEach(c=>c.value="");aplicar()};
$("#fx").addEventListener("click",lim);const f2=$("#fx2");if(f2)f2.addEventListener("click",lim)}
/* ---- ficha de producto: ciudad, cantidad, comprar ---- */
const bb=$(".bb");if(bb){const ci=$("#ci"),etx=$("#etx"),tar=+bb.dataset.tarifa,env=bb.dataset.envio==="1";let dias=null;
const m=n=>"$"+n.toLocaleString("es-CO");
fetch("/fa-ciudades.json").then(r=>r.json()).then(d=>{dias=d}).catch(()=>{});
ci.addEventListener("change",()=>{if(!ci.value){etx.textContent="Escoge tu ciudad para ver cuánto tarda y cuánto cuesta el envío.";return}
const d=dias&&dias[ci.value];const t=d?`${d} a ${d+2} días hábiles`:"2 a 4 días hábiles";
etx.innerHTML=`<b>${ci.value}:</b> llega en ${t}. ${env?"Envío: "+m(tar)+" por pedido.":"<b>Envío gratis.</b>"}`});
const qn=$("#qn"),cant=()=>Math.max(1,Math.min(10,parseInt(qn.value)||1));
$("#qm").addEventListener("click",()=>{qn.value=Math.max(1,cant()-1)});$("#qp").addEventListener("click",()=>{qn.value=Math.min(10,cant()+1)});
const add=ir=>{const pid=$("#cmp").dataset.pid;try{dataLayer.push({event:"add_to_cart",boton:ir?"comprar_ahora":"agregar_carrito",item_id:pid})}catch{}
FYCart.agregar(pid,false,cant());if(ir)location.href="/carrito.php";else FYCart.aviso("Agregado al carrito")};
$("#cmp").addEventListener("click",()=>add(true));$("#agr").addEventListener("click",()=>add(false))}
document.addEventListener("click",e=>{const a=e.target.closest('a[href*="wa.me/"]');if(a)dataLayer.push({event:"whatsapp",pagina:location.pathname})},true);
})();
