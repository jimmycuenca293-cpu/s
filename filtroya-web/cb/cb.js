/* Consulta de disponibilidad: escribes tu ciudad y ves al instante si llegamos, cuánto demora y los filtros que puedes pedir.
   Todo se resuelve en el navegador con /ciudades.json y /productos.json. La ubicación (si el cliente la usa) no se envía ni se guarda. */
(function(){
  var q=document.getElementById('dq'),sug=document.getElementById('dsug'),res=document.getElementById('dres'),loc=document.getElementById('dloc');
  if(!q||!res)return;
  var C=null,P=null,pend=[];
  function norm(s){return s.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase()}
  function esc(s){var d=document.createElement('div');d.textContent=s;return d.innerHTML}
  function load(cb){
    if(C&&P){cb();return}
    pend.push(cb);if(pend.length>1)return;
    Promise.all([fetch('/ciudades.json').then(function(r){return r.json()}),fetch('/productos.json').then(function(r){return r.json()})]).then(function(a){C=a[0];P=a[1];pend.forEach(function(f){f()});pend=[]}).catch(function(){pend=[];res.hidden=false;res.className='dres no';res.innerHTML='No pudimos cargar las ciudades. Recarga la página o escríbenos por WhatsApp.'});
  }
  function lista(t){
    var n=norm(t.trim()),out=[];
    if(n.length<2)return out;
    for(var i=0;i<C.length;i++){
      var x=norm(C[i].n),sc=-1;
      if(x===n)sc=0;else if(x.indexOf(n)===0)sc=1;else if(x.indexOf(' '+n)>-1)sc=2;else if(n.length>2&&x.indexOf(n)>-1)sc=3;
      if(sc>=0)out.push([sc,C[i].m?0:1,C[i]]);
    }
    out.sort(function(a,b){return a[0]-b[0]||a[1]-b[1]});
    return out.slice(0,8).map(function(r){return r[2]});
  }
  function pintaSug(l){
    sug.innerHTML='';
    if(!l.length){sug.hidden=true;return}
    l.forEach(function(c){var b=document.createElement('button');b.type='button';b.setAttribute('role','option');b.innerHTML='<b></b><small></small>';b.firstChild.textContent=c.n;b.lastChild.textContent=c.d;b.addEventListener('mousedown',function(e){e.preventDefault();elige(c)});sug.appendChild(b)});
    sug.hidden=false;
  }
  function wa(c,p){return 'https://wa.me/'+P.wa+'?text='+encodeURIComponent(p?'Hola, quiero consultar disponibilidad del '+p.n+' ('+p.ref+') en '+c.n+', '+c.d+'.':'Hola, quiero consultar disponibilidad de filtros '+P.marca+' en '+c.n+', '+c.d+'.')}
  function elige(c,cerca){
    q.value=c.n;sug.hidden=true;res.hidden=false;res.className='dres';
    var h='<div class="dok"><span class="ck">✓</span><div><b>Sí, tenemos disponibilidad en '+esc(c.n)+'</b><span>'+esc(c.d)+' · entrega estimada en '+esc(c.t)+' · pago contra entrega'+(cerca?' · ciudad más cercana a tu ubicación':'')+'</span></div></div><div class="dgrid">';
    P.prods.forEach(function(p){
      var href=p.u+(c.m?c.s+'/':'');
      h+='<article class="dp"><img src="'+p.img+'" alt="'+esc(p.n+' '+p.ref)+'" width="120" height="120" loading="lazy"><div><b>'+esc(p.n)+'</b><small>'+esc(p.ref)+' · '+esc(p.tipo)+'</small><div class="dpb"><a class="btn o s" href="'+href+'">Ver</a><a class="btn wa s" target="_blank" rel="noopener" href="'+wa(c,p)+'">Pedir por WhatsApp</a></div></div></article>';
    });
    h+='</div><p class="dn"><a href="'+c.u+'">Ver la página de '+esc(c.n)+' →</a> · <a target="_blank" rel="noopener" href="'+wa(c)+'">Hablar con un asesor</a></p>';
    res.innerHTML=h;
  }
  q.addEventListener('input',function(){load(function(){res.hidden=true;pintaSug(lista(q.value))})});
  q.addEventListener('focus',function(){load(function(){})});
  q.addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();load(function(){var l=lista(q.value);if(l.length)elige(l[0])})}});
  document.addEventListener('click',function(e){if(!e.target.closest('.dq'))sug.hidden=true});
  function rad(x){return x*Math.PI/180}
  function km(a,b,c,d){var s1=Math.sin(rad(c-a)/2),s2=Math.sin(rad(d-b)/2);return 12742*Math.asin(Math.sqrt(s1*s1+Math.cos(rad(a))*Math.cos(rad(c))*s2*s2))}
  function aviso(t){res.hidden=false;res.className='dres no';res.innerHTML=t}
  if(loc)loc.addEventListener('click',function(){
    if(location.protocol==='http:'&&location.hostname!=='localhost'&&location.hostname!=='127.0.0.1'){aviso('Para usar tu ubicación el sitio debe abrirse con <b>https</b>. Escribe tu ciudad arriba y te decimos si llegamos.');return}
    if(!navigator.geolocation){aviso('Tu navegador no permite detectar la ubicación. Escribe tu ciudad arriba.');return}
    loc.disabled=true;loc.textContent='Buscando…';
    navigator.geolocation.getCurrentPosition(function(p){
      loc.disabled=false;loc.textContent='Usar mi ubicación';
      var la=p.coords.latitude,lo=p.coords.longitude;
      if(la<-4.5||la>13.6||lo<-82.1||lo>-66.7){aviso('<b>Parece que estás fuera de Colombia.</b> Solo enviamos dentro de Colombia. Escribe la ciudad de entrega arriba.');return}
      load(function(){var b=null,bd=1e9;for(var i=0;i<C.length;i++){if(C[i].la==null)continue;var k=km(la,lo,C[i].la,C[i].lo);if(k<bd){bd=k;b=C[i]}}if(b)elige(b,1);else aviso('No pudimos ubicarte. Escribe tu ciudad arriba.')});
    },function(e){
      loc.disabled=false;loc.textContent='Usar mi ubicación';
      aviso(e&&e.code===1?'No diste permiso para usar tu ubicación. No hay problema: escribe tu ciudad arriba y te decimos si llegamos.':'No pudimos detectar tu ubicación. Escribe tu ciudad arriba.');
    },{timeout:12000,maximumAge:300000});
  });
})();
