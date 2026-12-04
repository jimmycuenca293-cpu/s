(function(){
var WA=document.documentElement.getAttribute('data-wa')||'';
window.dataLayer=window.dataLayer||[];
function wa(t){return 'https://wa.me/'+WA+'?text='+encodeURIComponent(t)}
// Formulario de cotización -> WhatsApp con el mensaje armado
var q=document.getElementById('qf');
if(q){q.addEventListener('submit',function(e){e.preventDefault();var g=function(n){var x=q.elements[n];return x?x.value.trim():''};
var m='Hola, quiero cotizar en Cali: '+g('srv')+(g('marca')?'. Marca: '+g('marca'):'')+(g('modelo')?'. Modelo: '+g('modelo'):'')+(g('zona')?'. Barrio: '+g('zona'):'')+'.';
dataLayer.push({event:'whatsapp_click',label:'formulario'});window.open(wa(m),'_blank','noopener')})}
// Calculadora de acceso (orientativa)
var c=document.getElementById('calc');
if(c){c.addEventListener('submit',function(e){e.preventDefault();var a=parseFloat(c.elements.ancho.value),b=parseFloat(c.elements.paso.value),r=document.getElementById('res');
if(!(a>0)||!(b>0)){r.className='res on mid';r.innerHTML='Escribe las dos medidas en centímetros.';return}
var cls,t,s;
if(b>=a+5){cls='ok';t='Probablemente pasa entero.';s='Te sobran '+Math.round(b-a)+' cm. Igual confirmamos medidas, giros y ascensor antes de mover el equipo.'}
else if(b>=a){cls='mid';t='Está muy justo.';s='Solo sobran '+Math.round(b-a)+' cm: lo más seguro es retirar las puertas o hacer una medición previa.'}
else{cls='no';t='Probablemente no pasa entero.';s='Faltan '+Math.round(a-b)+' cm. En muchos nevecones se pueden retirar las puertas para pasar el cuerpo; cuéntanos el modelo.'}
r.className='res on '+cls;var msg='Hola, mi nevecón mide '+a+' cm de ancho y el paso más angosto mide '+b+' cm. ¿Pueden retirar las puertas y montarlo en Cali?';
r.innerHTML='<b>'+t+'</b><small>'+s+' (Cálculo orientativo.)</small><a class="btn btn-wa btn-s" style="margin-top:12px" href="'+wa(msg)+'" target="_blank" rel="noopener">Consultar por WhatsApp</a>';
dataLayer.push({event:'calculadora_acceso',resultado:cls})})}
// Seguimiento de clics para Google Ads (WhatsApp y llamada)
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;var h=a.getAttribute('href')||'';
if(h.indexOf('wa.me')>-1)dataLayer.push({event:'whatsapp_click',label:a.getAttribute('data-l')||location.pathname});
else if(h.indexOf('tel:')===0)dataLayer.push({event:'call_click',label:a.getAttribute('data-l')||location.pathname})});
// Aparición suave
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target)}})},{threshold:.12});document.querySelectorAll('.reveal').forEach(function(n){io.observe(n)})}
else document.querySelectorAll('.reveal').forEach(function(n){n.classList.add('in')});
})();
