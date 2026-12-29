const {chromium}=require("playwright"),{pathToFileURL}=require("url"),path=require('path');
(async()=>{
const b=await chromium.launch({executablePath:"C:/Program Files/Google/Chrome/Application/chrome.exe",headless:true,args:["--enable-unsafe-swiftshader","--use-gl=angle","--use-angle=swiftshader","--disable-background-networking"]});
try{
const page=await b.newPage({viewport:{width:1500,height:980},deviceScaleFactor:1});
page.on('pageerror',e=>console.error(e.message.slice(0,280)));page.on('console',msg=>{if(msg.type()==='error')console.log(msg.text().slice(0,240))});
await page.goto(pathToFileURL(path.resolve('output/ShuntCooling.html')).href);await page.waitForSelector('canvas',{timeout:6000});
for(let k of [0,1,2,3,4,5,6,7,8]){
 await page.locator('nav button').nth(k).click();
 if(!await page.evaluate(()=>Number.isFinite(cam.left)&&renderer.info.render.triangles>0&&!renderer.getContext().isContextLost()))throw Error('View failed '+k);await page.waitForTimeout(150);await page.screenshot({path:'work/view'+k+'.png'});console.log('view',k)
}
await page.locator('nav button').first().click();
await page.locator('#layers button').first().click();
await page.locator('#range').fill('53');await page.locator('#plus').click();await page.mouse.move(300,390);await page.mouse.down();await page.mouse.move(390,600);await page.mouse.up();
console.log(await page.evaluate(()=>[factor,zoom,az,objects.arm.visible]));
}finally{await b.close()}
})().catch(e=>{console.log(e.message.slice(0,650));process.exitCode=1})

