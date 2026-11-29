// Datos de EJEMPLO (solo si config.js no tiene Supabase). Imágenes demo de picsum.photos.
(function(){
const im=(s,w=600,h=400)=>`https://picsum.photos/seed/${s}/${w}/${h}`;
const bars={ixtapa:["Taboo Beach Club","Mamba Beach Club","Azúl Lounge & Bar","La Catrina Cantina","Santino Discoteca"],
 acapulco:["Baby'O","Palladium","La Catrina Beach Club","Singular","Terraza"],
 lzc:["Bungalow Beach Club","Distrito 609","La Chopería LZC","Marea Rooftop","Santino Club"]};
const place={ixtapa:"Zona Hotelera, Ixtapa",acapulco:"Costera Miguel Alemán, Acapulco",lzc:"Blvd. Playero, Lázaro Cárdenas"};
const ll={ixtapa:[17.67,-101.65],acapulco:[16.85,-99.88],lzc:[17.96,-102.2]};
const cats={local:"Local",nacional:"México",internacional:"Mundo",ia:"Inteligencia Artificial",tecnologia:"Tecnología",ciberseguridad:"Ciberseguridad",sabias:"¿Sabías que?",tips:"Consejos",turismo:"Turismo"};
const D={articles:[],businesses:[],business_images:[],promotions:[],events:[],ads:[]};
Object.keys(bars).forEach(c=>{
 Object.entries(cats).forEach(([k,t])=>{for(let i=1;i<=4;i++)D.articles.push({id:`${c}-${k}-${i}`,city_id:c,category:k,title:`${t}: nota de ejemplo ${i} (${c.toUpperCase()})`,subtitle:"Texto de ejemplo; se reemplaza con noticias reales de las fuentes.",image:im(c+k+i),source_name:"Fuente demo",source_url:"#",is_manual:false,priority:0,status:"published",published_at:new Date(Date.now()-i*36e5).toISOString()})});
 D.articles.push({id:c+"-manual",city_id:c,category:"local",title:"NOTA MANUAL del panel: aparece arriba de las automáticas",subtitle:"Prioridad alta publicada desde el admin.",body:"Cuerpo de la nota manual.",image:im(c+"man"),is_manual:true,priority:9,status:"published",published_at:new Date().toISOString()});
 bars[c].forEach((n,i)=>{const id=`${c}-b${i}`;
  D.businesses.push({id,city_id:c,category:"bar",slug:"bar-"+(i+1),name:n,template:i%2+1,plan:i<2?"pro":"free",logo:im("logo"+id,200,200),cover:im("cov"+id,1400,700),description:"Descripción de ejemplo. El dueño la edita desde su panel.",address:place[c],lat:ll[c][0]+i*.002,lng:ll[c][1]+i*.002,hours:"18:00 - 02:00",phone:"000 000 0000",instagram:"@"+n.replace(/\W/g,"").toLowerCase(),facebook:"https://facebook.com/",whatsapp:"5210000000000",modules:{whatsapp:1,reservations:1,gallery:1,events:1,facebook:1,links:1,promos:1},lynk_url:"#",active:true});
  for(let k=0;k<10;k++)D.business_images.push({id:id+k,business_id:id,url:im(id+"g"+k),sort:k});
  D.events.push({id:id+"e",business_id:id,city_id:c,title:"Noche especial (ejemplo)",starts_at:new Date(Date.now()+864e5*(i+2)).toISOString()});
 });
 D.promotions.push({id:c+"p",city_id:c,business_id:c+"-b0",title:"2x1 en bebidas (ejemplo)",body:"Promoción demo",active:true});
});
window.DEMO=D;})();
