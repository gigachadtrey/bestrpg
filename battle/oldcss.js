/* For browsers that don't know some of the newer CSS in style.css (:has, translate, inset, aspect-ratio, color-mix): a rewritten copy of the sheet. index.html loads this only when it is needed. */
(function(){
var x=new XMLHttpRequest(),link=document.querySelector('link[href^="style.css"]'),v=/[?&]v=(\d+)/.exec(location.search),R=[];
function yes(p,q){try{return CSS.supports(p,q)}catch(e){return false}}
function rewrite(s){
 if(!yes('selector(:has(a))')){
  for(var i;(i=s.indexOf(':has('))>=0;){
   var d=1,j=i+5;while(d&&j<s.length){if(s[j]==='(')d++;if(s[j]===')')d--;j++}
   var inner=s.slice(i+5,j-1),b=i;while(b>0&&'{},'.indexOf(s[b-1])<0)b--;
   var base=s.slice(b,i).replace(/^\s+/,''),neg=base.slice(-5)===':not(';if(neg)base=base.slice(0,-5);
   var key=base+'|'+inner,n=-1;for(var k=0;k<R.length;k++)if(R[k].key===key)n=k;
   if(n<0){n=R.length;R.push({key:key,base:base,inner:inner.charAt(0)==='>'?':scope '+inner:inner})}
   s=s.slice(0,i)+'.has-'+n+(!neg&&inner.charAt(0)==='#'?':not(#none)':'')+s.slice(j)}}
 if(!yes('translate','1px'))s=s.replace(/([;{])translate:(-?[\d.]+\w*%?) (-?[\d.]+\w*%?)/g,'$1transform:translate($2,$3)').replace(/([;{])scale:([\d.]+)/g,'$1transform:scale($2)').replace(/([;{])rotate:(-?[\d.]+deg)/g,'$1transform:rotate($2)').replace(/([;{])translate:none/g,'$1transform:none');
 if(!yes('inset','0'))s=s.replace(/([;{])inset:([^;}]+)/g,function(t,a,q){q=q.split(' ');var r=q[1]||q[0],b=q[2]||q[0],l=q[3]||r;return a+'top:'+q[0]+';right:'+r+';bottom:'+b+';left:'+l});
 if(!yes('aspect-ratio','1'))s+='\n.pf{height:auto}.pf::before{content:"";display:block;padding-top:115%}#bag .pcard .pf,#bag .who .pf{flex:none;width:174px;height:200px}@media(max-height:560px){#bag .pcard .pf,#bag .who .pf{width:87px;height:100px}}#bag .pcard .pf::before,#bag .who .pf::before{display:none}';
 if(!yes('color','color-mix(in srgb,red 20%,blue)'))s=s.replace(/color-mix\(in srgb,var\((--\w+)\) \d+%,[^)]*\)/g,function(t){return/1[0-9]?%|2\d%/.test(t)?'#2b2832':'#6b6570'});
 return s}
function look(){for(var i=0;i<R.length;i++){var L=document.querySelectorAll(R[i].base);for(var k=0;k<L.length;k++){var on=false;try{on=!!L[k].querySelector(R[i].inner)}catch(e){}if(on!==L[k].classList.contains('has-'+i))L[k].classList[on?'add':'remove']('has-'+i)}}}
var due=0;function soon(){if(due)return;due=1;Promise.resolve().then(function(){due=0;look()})}
x.open('GET','style.css'+(v?'?v='+v[1]:''));x.onload=function(){if(x.status>=400)return;var e=document.createElement('style');e.textContent=rewrite(x.responseText);link.parentNode.insertBefore(e,link.nextSibling);link.disabled=true;
 if(R.length){look();new MutationObserver(soon).observe(document.body,{subtree:true,childList:true,attributes:true,attributeFilter:['hidden','class']})}};x.send()})();
