const {chromium}=require('playwright'),{pathToFileURL}=require('url'),path=require('path');
(async()=>{
const b=await chromium.launch({executablePath:"C:/Program Files/Google/Chrome/Application/chrome.exe",headless:true,args:["--enable-unsafe-swiftshader","--use-gl=angle","--use-angle=swiftshader","--disable-background-networking"]});
try{
const page=await b.newPage({viewport:{width:1240,height:870},deviceScaleFactor:1.5});
page.on('pageerror',e=>console.error(e.message.slice(0,240)));
await page.goto(pathToFileURL(path.resolve('output/ShuntCooling.html')).href);
await page.addStyleTag({content:'header,aside,#hint,#label,#bar,#tip{display:none!important} main{height:100dvh} #leaders text{font-size:16px}'});
for(let [k,file] of [[0,'Assembly'],[1,'Exploded'],[3,'Section-BB'],[8,'Section-AA']]){
 await page.evaluate(k=>loadMode(k),k);
 await page.screenshot({path:'output/'+file+'.png'});
}
}finally{await b.close()}
})()
