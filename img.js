// Picks a photo of the plated dish from Wikimedia Commons.
// It reads each candidate's title, description and categories, keeps food photos
// (dish, plate, salad, cuisine…) and drops people, plants, fields, markets, drawings.
(function(){
const KEY="img-cache3";let C={};try{C=JSON.parse(localStorage.getItem(KEY)||"{}")}catch(e){}
const GOOD=/\b(dish|dishes|food|foods|cuisine|salad|salads|meal|plate|plated|bowl|breakfast|lunch|dinner|served|serving|cooked|baked|grilled|roasted|fried|recipe|soup|sandwich|wrap|burrito|taco|tacos|pasta|lasagna|rice|kebab|steak|fillet|toast|pancake|omelette|omelet|eggs|porridge|oatmeal|yogurt|curry|stew|skewer|souvlaki|gyro|pita|pizza|noodles|sushi|bread|cheese|chicken dishes|fish dishes|meat dishes|vegetable dishes)\b/i;
const BAD=/\b(people|person|men|women|man|woman|boy|girl|child|children|portrait|farmer|farmers|farm|farming|agricultur|harvest|field|fields|plantation|cultivat|crop|crops|plant|plants|flora|flower|flowers|botan|seed|seeds|leaves|garden|gardens|tree|trees|wild|market|markets|shop|store|supermarket|vendor|street|building|restaurant exterior|logo|drawing|illustration|diagram|map|painting|poster|stamp|cartoon|packaging|package|label|advert|book|menu|festival|parade|animal|animals|livestock|cattle|cow|cows|chickens|poultry farm|fishing|fish market|live fish|aquarium|ichthyolog|specimen|anatomy|museum)\b/i;
function score(p,i){
 const cats=(p.categories||[]).map(c=>c.title.replace(/^Category:/,"")).join(" | ");
 const md=(p.imageinfo&&p.imageinfo[0].extmetadata)||{};
 const txt=(p.title+" | "+cats+" | "+((md.ImageDescription||{}).value||"")+" | "+((md.Categories||{}).value||"")).replace(/<[^>]+>/g," ");
 let s=0;const g=txt.match(new RegExp(GOOD.source,"gi"));const b=txt.match(new RegExp(BAD.source,"gi"));
 s+=Math.min(g?g.length:0,6)*2;s-=(b?b.length:0)*5;
 const w=p.imageinfo&&p.imageinfo[0].width,h=p.imageinfo&&p.imageinfo[0].height;
 if(w&&h&&(w<400||h<300))s-=3;
 return s-i*0.3;
}
async function search(q){
 const u="https://commons.wikimedia.org/w/api.php?action=query&format=json&origin=*&generator=search&gsrnamespace=6&gsrlimit=12"+
  "&prop=imageinfo|categories&cllimit=max&clshow=!hidden&iiprop=url|size|extmetadata&iiextmetadatafilter=ImageDescription|Categories&iiurlwidth=600"+
  "&gsrsearch="+encodeURIComponent(q+" filetype:bitmap");
 const j=await (await fetch(u)).json();if(!j.query)return [];
 return Object.values(j.query.pages).sort((a,b)=>a.index-b.index);
}
window.pickImg=async function(q){
 if(!q)return;if(C[q])return C[q];
 let best=null,bs=-1e9;
 for(const term of [q+" dish",q]){
  let ps=[];try{ps=await search(term)}catch(e){}
  ps.forEach((p,i)=>{const s=score(p,i);if(s>bs&&p.imageinfo){bs=s;best=p}});
  if(bs>=4)break;
 }
 if(!best||bs<2)return;
 const u=best.imageinfo[0].thumburl||best.imageinfo[0].url;
 C[q]=u;try{localStorage.setItem(KEY,JSON.stringify(C))}catch(e){}
 return u;
};
})();
