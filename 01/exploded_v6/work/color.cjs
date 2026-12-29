const {chromium}=require('playwright'),fs=require('fs'),{pathToFileURL}=require('url'),path=require('path');
(async()=>{
const b=await chromium.launch({executablePath:"C:/Program Files/Google/Chrome/Application/chrome.exe",headless:true,args:["--enable-unsafe-swiftshader","--use-gl=angle","--use-angle=swiftshader","--disable-background-networking"]});
try{
const page=await b.newPage({viewport:{width:1800,height:1120},deviceScaleFactor:2});
await page.goto(pathToFileURL(path.resolve('../model_3d/output/ShuntCooling.html')).href);
await page.addStyleTag({content:'header,aside,#hint,#label,#bar,#tip{display:none!important} main{height:100dvh} #stage{background:white}'});
await page.evaluate(labels=>{
 loadMode(1);span=112/.72;draw();
 let svg=document.querySelector('#leaders');svg.innerHTML='';svg.setAttribute('viewBox','0 0 180 112');
 for(let [txt,tx,ty,stop,elbow,x,y] of labels){
 svg.innerHTML+='<path d="M'+stop+' '+ty+' H'+elbow+' L'+x+' '+y+'" stroke="#20394b" stroke-width=".28" fill="none"/><circle cx="'+x+'" cy="'+y+'" r=".57" fill="#20394b" stroke="white" stroke-width=".2"/><text x="'+tx+'" y="'+(ty+1.4)+'" text-anchor="middle" font-size="4.2" font-family="Microsoft YaHei" fill="#172d3d">'+txt+'</text>'
 }
},JSON.parse(fs.readFileSync('work/labels.json','utf8')));
await page.screenshot({path:'output/PNG/Fig01_color.png'});
}finally{await b.close()}
})()
