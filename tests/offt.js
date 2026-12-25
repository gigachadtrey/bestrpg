const{chromium}=require('playwright');(async()=>{const b=await chromium.launch(),c=await b.newContext(),p=await c.newPage();p.on('console',m=>/offline|worker/.test(m.text())&&console.log('LOG',m.text()));
const note=()=>p.evaluate(()=>document.querySelector('.keep')?.textContent);
await p.goto('http://localhost:8741/');await p.waitForSelector('#press',{timeout:40000});await p.click('#press');let l='';for(let i=0;i<45;i++){const n=await note();if(n!==l)console.log(i,l=n);if(/Ready to play/.test(n))break;await p.waitForTimeout(500)}
await c.setOffline(true);await p.reload();await p.waitForSelector('#press',{timeout:20000}).then(()=>console.log('OFFLINE title opens'),e=>console.log('offline FAILED'));await b.close()})()
