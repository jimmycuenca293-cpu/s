/* buscador de ciudades: carga /ciudades.json una sola vez y filtra mientras escribes */
(function(){
  var q=document.getElementById('q'),h=document.getElementById('hits');
  if(!q||!h)return;
  var data=null,loading=false;
  function norm(s){return s.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase()}
  function pinta(){
    var t=norm(q.value.trim());h.innerHTML='';
    if(t.length<2||!data)return;
    var n=0;
    for(var i=0;i<data.length&&n<24;i++){
      var d=data[i];
      if(norm(d[0]).indexOf(t)===0||norm(d[0]).indexOf(' '+t)>-1||(t.length>3&&norm(d[0]).indexOf(t)>-1)){
        var a=document.createElement('a');a.href=d[2];
        a.innerHTML='<b></b><small></small>';a.firstChild.textContent=d[0];a.lastChild.textContent=d[1]+' · entrega en '+d[3];
        h.appendChild(a);n++;
      }
    }
    if(!n){var p=document.createElement('p');p.textContent='No encontramos esa ciudad. Escríbenos por WhatsApp y la revisamos.';h.appendChild(p)}
  }
  function carga(){
    if(data||loading)return;loading=true;
    fetch('/ciudades.json').then(function(r){return r.json()}).then(function(j){data=j;pinta()}).catch(function(){loading=false});
  }
  q.addEventListener('focus',carga);q.addEventListener('input',function(){carga();pinta()});
})();

/* detector de ubicación: todo ocurre en el navegador; la ubicación no se envía ni se guarda */
(function(){
  var btn=document.getElementById('loc'),res=document.getElementById('locres');
  if(!btn||!res)return;
  function rad(x){return x*Math.PI/180}
  function km(a,b,c,d){var h=Math.sin(rad(c-a)/2)*Math.sin(rad(c-a)/2)+Math.cos(rad(a))*Math.cos(rad(c))*Math.sin(rad(d-b)/2)*Math.sin(rad(d-b)/2);return 12742*Math.asin(Math.sqrt(h))}
  function msg(h,no){res.className='locres'+(no?' no':'');res.hidden=false;res.innerHTML=h}
  function esc(s){var d=document.createElement('div');d.textContent=s;return d.innerHTML}
  btn.addEventListener('click',function(){
    if(!navigator.geolocation){msg('Tu navegador no permite detectar la ubicación. Escribe tu ciudad en el buscador.',1);return}
    btn.disabled=true;btn.textContent='Buscando…';
    navigator.geolocation.getCurrentPosition(function(p){
      var la=p.coords.latitude,lo=p.coords.longitude;
      btn.disabled=false;btn.textContent='Detectar de nuevo';
      if(la<-4.5||la>13.6||lo<-82.1||lo>-66.7){msg('<b>Parece que estás fuera de Colombia.</b> Por ahora solo enviamos dentro de Colombia. Si estás de viaje, escribe la ciudad de entrega en el buscador.',1);return}
      fetch('/ciudades.json').then(function(r){return r.json()}).then(function(j){
        var best=null,bd=1e9;
        for(var i=0;i<j.length;i++){var d=j[i];if(d.length<6)continue;var k=km(la,lo,d[4],d[5]);if(k<bd){bd=k;best=d}}
        if(!best){msg('No pudimos ubicarte. Escribe tu ciudad en el buscador.',1);return}
        var wa=document.querySelector('.fwa');var href=wa?wa.getAttribute('href'):'#';
        msg('<b>¡Sí tenemos cobertura en tu zona!</b><br>Estás cerca de <b>'+esc(best[0])+'</b>, '+esc(best[1])+(bd>1?' (a unos '+Math.round(bd)+' km)':'')+'. Entrega estimada: '+esc(best[3])+'. Pagas contra entrega.<br><a href="'+best[2]+'">Ver filtros para '+esc(best[0])+' →</a> · <a href="'+href+'" target="_blank" rel="noopener">Pedir asesoría por WhatsApp →</a>');
      }).catch(function(){msg('No pudimos consultar las ciudades. Intenta con el buscador.',1)});
    },function(e){
      btn.disabled=false;btn.textContent='Detectar mi ubicación';
      msg(e&&e.code===1?'No pudimos acceder a tu ubicación porque no diste el permiso. Escribe tu ciudad en el buscador y te decimos si llegamos.':'No pudimos detectar tu ubicación. Escribe tu ciudad en el buscador.',1);
    },{enableHighAccuracy:false,timeout:12000,maximumAge:300000});
  });
})();
