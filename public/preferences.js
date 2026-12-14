'use strict';
(()=>{
 const key='vivuPreferences',defaults={theme:'system',motion:true,payment:'cash'},darkQuery=matchMedia('(prefers-color-scheme: dark)'),motionQuery=matchMedia('(prefers-reduced-motion: reduce)');
 const normalize=v=>({theme:['light','dark','system'].includes(v?.theme)?v.theme:'system',motion:typeof v?.motion==='boolean'?v.motion:true,payment:['bank','cash'].includes(v?.payment)?v.payment:'cash'});
 function read(){try{return normalize(JSON.parse(localStorage.getItem(key)||'{}'))}catch{return {...defaults}}}
 let value=read();
 function apply(){const dark=value.theme==='dark'||value.theme==='system'&&darkQuery.matches;document.documentElement.dataset.theme=dark?'dark':'light';document.documentElement.dataset.motion=value.motion&&!motionQuery.matches?'on':'off';const meta=document.querySelector('meta[name="theme-color"]');if(meta)meta.content=dark?'#101f1a':'#0bb586';window.dispatchEvent(new CustomEvent('vivupreferenceschange',{detail:{...value}}))}
 window.ViVuPreferences={get:()=>({...value}),set:patch=>{value=normalize({...value,...patch});try{localStorage.setItem(key,JSON.stringify(value))}catch{}apply()},motionEnabled:()=>document.documentElement.dataset.motion==='on'};
 darkQuery.addEventListener('change',apply);motionQuery.addEventListener('change',apply);window.addEventListener('storage',event=>{if(event.key===key||event.key===null){value=read();apply()}});apply();
})();
