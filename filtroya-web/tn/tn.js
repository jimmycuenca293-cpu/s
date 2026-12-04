(()=>{"use strict";
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const norm=s=>s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[^a-z0-9]+/g," ").trim();
const WA="__WA__";
window.dataLayer=window.dataLayer||[];
/* ---- barra inferior: buscar ---- */
document.addEventListener("click",e=>{if(e.target.closest("[data-buscar]")){e.preventDefault();window.scrollTo({top:0,behavior:"smooth"});const nv=document.querySelector("#nv");if(nv)nv.classList.remove("on");setTimeout(()=>{const q=document.querySelector("#q");if(q)q.focus()},350)}});
/* ---- menú móvil ---- */
const bg=$("#bg"),nv=$("#nv");if(bg&&nv)bg.addEventListener("click",()=>nv.classList.toggle("on"));
/* ---- buscador ---- */
const q=$("#q"),res=$("#res"),qc=$("#qc");let D=null;
async function cargar(){if(D)return D;try{D=await(await fetch("/tn-buscar.json")).json();D.forEach(x=>x.n=norm(x.k+" "+x.t))}catch{D=[]}return D}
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
/* ---- ciudad de envío: buscar, detectar con la ubicación del navegador y recordar ---- */
const LS={get(k,d){try{const v=localStorage.getItem(k);return v?JSON.parse(v):d}catch{return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch{}}};
let MU=null;const cargarMU=async()=>{if(MU)return MU;try{MU=await(await fetch("/tn-muni.json")).json()}catch{MU=[]}return MU};
const FA=window.FA={ciudad:()=>LS.get("fy_city",""),dias:l=>{const m=(MU||[]).find(x=>x[0]===l);return m?m[2]:null}};
const pk=$("#pk"),psq=$("#psq"),pl=$("#pl"),pmsg=$("#pmsg");
function pintarCiudad(){const c=FA.ciudad();$$("[data-city]").forEach(e=>e.textContent=c||"Elige tu ciudad");eta()}
async function eta(){const etx=$("#etx");if(!etx)return;const c=FA.ciudad(),bb=$(".bb");if(!c){etx.textContent="Escoge tu ciudad y te mostramos en cuántos días llega.";return}
await cargarMU();const d=FA.dias(c),env=bb.dataset.envio==="1",tar=+bb.dataset.tarifa;
etx.innerHTML=`<b>Enviar a ${c}:</b> llega en ${d?d+" a "+(d+2):"2 a 4"} días hábiles. ${env?"Envío: $"+tar.toLocaleString("es-CO")+" por pedido.":"<b>Envío gratis.</b>"}`}
function fijar(l){LS.set("fy_city",l);pintarCiudad();window.dispatchEvent(new CustomEvent("fa-city",{detail:l}));cerrar()}
function msg(t,e){pmsg.hidden=!t;pmsg.className="pmsg"+(e?" e":"");pmsg.textContent=t||""}
const abrir=async()=>{pk.hidden=false;msg("");await cargarMU();lista(psq.value);psq.focus()};
function cerrar(){pk.hidden=true}
function lista(v,sug){const n=norm(v);let r=n.length<2?MU.filter(x=>x.length>4).slice(0,12):MU.filter(x=>norm(x[0]+" "+x[1]).includes(n)).slice(0,12);
if(sug)r=[sug].concat(r.filter(x=>x!==sug));
pl.innerHTML=r.map(x=>`<li><button type="button" data-c="${x[0].replace(/"/g,"&quot;")}"${x===sug?' class="sug"':""}>${x[0]}<small>${x[1]}${x===sug?" · sugerida":""}</small></button></li>`).join("")||'<li style="padding:10px">No encontramos ese municipio. Escríbenos por WhatsApp y lo revisamos.</li>'}
const dist=(a,b,c,d)=>{const R=6371,r=Math.PI/180,x=(c-a)*r,y=(d-b)*r,h=Math.sin(x/2)**2+Math.cos(a*r)*Math.cos(c*r)*Math.sin(y/2)**2;return 2*R*Math.asin(Math.sqrt(h))};
function detectar(){if(!navigator.geolocation){msg("Tu navegador no permite detectar la ubicación. Busca tu ciudad abajo.",1);return}
msg("Buscando tu ubicación…");navigator.geolocation.getCurrentPosition(async p=>{await cargarMU();let best=null,bd=1e9;
MU.forEach(x=>{if(x.length>4){const d=dist(p.coords.latitude,p.coords.longitude,x[4],x[5]);if(d<bd){bd=d;best=x}}});
if(best&&bd<120){msg(`Estás cerca de ${best[0]} (a ${Math.round(bd)} km). Si tu municipio es otro, búscalo abajo.`);lista(psq.value,best);try{dataLayer.push({event:"ciudad_detectada"})}catch{}}
else msg("No detectamos una ciudad principal cerca. Busca tu municipio en la lista.",1)},()=>msg("No pudimos usar tu ubicación (no diste permiso). Busca tu ciudad abajo.",1),{timeout:9000,maximumAge:600000})}
document.addEventListener("click",e=>{if(e.target.closest("[data-pick]")){e.preventDefault();abrir()}
else if(e.target.closest("#pkx")||e.target===pk)cerrar();
else if(e.target.closest("#pgeo"))detectar();
const b=e.target.closest("#pl [data-c]");if(b)fijar(b.dataset.c)});
if(psq)psq.addEventListener("input",()=>lista(psq.value));
document.addEventListener("keydown",e=>{if(e.key==="Escape"&&pk&&!pk.hidden)cerrar()});
pintarCiudad();
/* ---- ¿le sirve a mi nevecón? ---- */
const ck=$(".chk");if(ck){const mods=JSON.parse(ck.dataset.modelos||"[]"),ref=ck.dataset.ref,r=$("#cmr"),inp=$("#cm");
const nm=s=>s.toLowerCase().replace(/[^a-z0-9]/g,"");
async function comprobar(){const v=nm(inp.value);if(v.length<4){r.className="no";r.textContent="Escribe el modelo completo (mínimo 4 caracteres).";return}
if(mods.some(x=>nm(x).startsWith(v)||v.startsWith(nm(x)))){r.className="si";r.textContent="✓ Sí: ese modelo está en la lista del filtro "+ref+". Puedes comprarlo con confianza.";return}
let idx=[];try{idx=await(await fetch("/tn-buscar.json")).json()}catch{}
const o=idx.filter(x=>x.p&&nm(x.k).includes(v)).slice(0,2);
if(o.length){r.className="no";r.innerHTML="Ese modelo aparece con otro filtro: "+o.map(x=>`<a href="${x.u}">${x.t}</a>`).join(" o ")+".";return}
r.className="no";r.innerHTML=`No tenemos ese modelo en la lista. No significa que no le sirva: <a href="https://wa.me/${WA}?text=${encodeURIComponent("Hola, mi nevecon es "+inp.value.toUpperCase()+". ¿Le sirve el filtro "+ref+"?")}">escríbenos por WhatsApp</a> con el modelo o una foto del filtro y te confirmamos.`}
$("#cmb").addEventListener("click",comprobar);inp.addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();comprobar()}})}
/* ---- ficha de producto: cantidad y compra rápida ---- */
const bb=$(".bb");if(bb){const qn=$("#qn"),cant=()=>Math.max(1,Math.min(10,parseInt(qn.value)||1));
$("#qm").addEventListener("click",()=>{qn.value=Math.max(1,cant()-1)});$("#qp").addEventListener("click",()=>{qn.value=Math.min(10,cant()+1)});
const add=(ir,pago)=>{const pid=$("#cmp").dataset.pid;try{dataLayer.push({event:"add_to_cart",boton:ir?"comprar_ahora":"agregar_carrito",item_id:pid,pago})}catch{}
FYCart.agregar(pid,false,cant());if(pago)LS.set("fy_pago",pago);if(ir)location.href="/carrito.php";else FYCart.aviso("Agregado al carrito")};
$("#cmp").addEventListener("click",()=>add(true,"linea"));$("#agr").addEventListener("click",()=>add(false));$$("[data-barra]").forEach(x=>x.addEventListener("click",()=>add(true,x.dataset.barra)))}
document.addEventListener("click",e=>{const a=e.target.closest('a[href*="wa.me/"]');if(a)dataLayer.push({event:"whatsapp",pagina:location.pathname})},true);
})();
