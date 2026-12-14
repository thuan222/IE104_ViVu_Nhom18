'use strict';
// One presentation layer; request promises are never delayed by the animation.
(()=>{
 const minimum=2000,revealDelay=160,fade=180;
 let epoch=0,serial=0,shownAt=0,visible=false,hideTimer=null,fadeTimer=null;
 const pending=new Map(),element=()=>document.getElementById('routeLoader');
 function clearClosing(){clearTimeout(hideTimer);clearTimeout(fadeTimer);hideTimer=fadeTimer=null;element()?.classList.remove('is-leaving')}
 function reveal(){if(!pending.size)return;clearClosing();const el=element();if(!el)return;if(!visible){shownAt=performance.now();visible=true;el.hidden=false;el.showModal?.()}document.getElementById('app')?.setAttribute('aria-busy','true')}
 function finishWhenReady(){if(pending.size||!visible)return;clearClosing();hideTimer=setTimeout(()=>{if(pending.size)return;const el=element();el?.classList.add('is-leaving');fadeTimer=setTimeout(()=>{if(pending.size)return;el?.close?.();if(el)el.hidden=true;el?.classList.remove('is-leaving');visible=false;document.getElementById('app')?.removeAttribute('aria-busy')},fade)},Math.max(0,minimum-(performance.now()-shownAt)))}
 function beginRequest(){const token={id:++serial,epoch};clearClosing();pending.set(token.id,token);if(visible)reveal();else token.timer=setTimeout(reveal,revealDelay);return token}
 function beginRoute(needsData=true){for(const item of pending.values())clearTimeout(item.timer);pending.clear();epoch++;const token=beginRequest();clearTimeout(token.timer);if(needsData)reveal();else if(visible)shownAt=performance.now()-minimum;return token}
 function end(token){if(!token||token.epoch!==epoch||!pending.has(token.id))return;clearTimeout(token.timer);pending.delete(token.id);finishWhenReady()}
 const el=element();el?.addEventListener('cancel',event=>event.preventDefault());
 window.ViVuLoading={beginRoute,beginRequest,end};
})();
