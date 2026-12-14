'use strict';
(()=>{
 const normalize=s=>String(s??'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d').replace(/Đ/g,'D').toLowerCase().trim();
 const dayShift=(day,amount)=>{if(!/^\d{4}-\d{2}-\d{2}$/.test(day))return '';const d=new Date(day+'T12:00:00');if(!Number.isFinite(d.getTime()))return '';d.setDate(d.getDate()+amount);return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};
 const cleanHistory=value=>Array.isArray(value)?value.filter(x=>x&&typeof x.origin==='string'&&typeof x.destination==='string'&&x.origin!==x.destination&&x.origin.length<=100&&x.destination.length<=100).map(x=>({origin:x.origin,destination:x.destination})).filter((x,i,a)=>a.findIndex(y=>y.origin===x.origin&&y.destination===x.destination)===i).slice(0,5):[];
 const key='vivuRecentSearches';
 const recent=()=>{try{return cleanHistory(JSON.parse(localStorage.getItem(key)||'[]'))}catch{return []}};
 const remember=(origin,destination)=>{const list=cleanHistory([{origin,destination},...recent()]);try{localStorage.setItem(key,JSON.stringify(list))}catch{}return list};
 const ticketGroup=(b,now=Date.now())=>b.status==='cancelled'?'cancelled':b.legs?.length&&Math.max(...b.legs.map(l=>new Date(l.trip.arrival).getTime()))<=now?'completed':'upcoming';
 const matches=(b,q)=>normalize([b.code,b.name,...(b.legs||[]).flatMap(l=>[l.trip.origin,l.trip.destination,l.trip.operator])].join(' ')).includes(normalize(q));
 window.ViVuBookingTools={normalize,dayShift,cleanHistory,recent,remember,ticketGroup,matches};
})();
