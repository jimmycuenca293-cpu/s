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
