const {chromium}=require('playwright-core')
const {pathToFileURL}=require('url'), assert=require('assert')
;(async()=>{
 const b=await chromium.launch({...(process.env.BROWSER_PATH?{executablePath:process.env.BROWSER_PATH}:{channel:process.env.BROWSER_CHANNEL||'msedge'}),headless:true,args:['--enable-unsafe-swiftshader']})
 try{
 const p=await b.newPage({viewport:{width:960,height:620}})
 const errs=[]
 p.on('pageerror',e=>errs.push(e.message.slice(-220)))
 p.on('console',msg=>{if(msg.type()==='error')errs.push(msg.text().slice(-220))})
 await p.goto(process.env.MAP_TEST_URL||pathToFileURL('华工大学城3D地图.html').href)
 await p.waitForSelector('#loading',{state:'hidden',timeout:120000})
 const loc=async()=>p.locator('#pos').textContent()
 const alt=async()=>parseFloat(await p.locator('#alt').textContent())
 const press=async key=>{
  await p.keyboard.down(key);await p.waitForTimeout(490);await p.keyboard.up(key);await p.waitForTimeout(205)
  console.log(key,await loc(),await alt())
 }
 await p.keyboard.press('r')
 for(const k of ['w','s','a','d']){const x=await loc();await press(k);assert.notEqual(x,await loc())}
 const z=await alt();await press('e');const Z=await alt();assert(Z>z)
 await press('q');assert((await alt())<Z)
 let xy=await loc(),h=await alt()
 await press('ArrowRight')
 await press('ArrowUp')
 await press('z')
 assert.equal(xy,await loc());assert.equal(h,await alt())
 await p.keyboard.press('r')
 await p.locator('#marks').click()
 await p.mouse.move(385,300);await p.mouse.down();await p.mouse.move(500,100,{steps:3});await p.mouse.up()
 assert.equal(xy,await loc())
 console.log('drag rotation',await p.locator('#alt').textContent())
 await p.keyboard.press('Home')
 await p.waitForTimeout(1300)
 await p.keyboard.press('g')
 await p.waitForTimeout(750)
 assert((await alt())<6)
 assert.match(await p.locator('#walkChange').innerText(),/较步行起点\s+0\.0 m/)
 await p.keyboard.press('g')
 assert(await p.locator('#walkChange').isHidden())
 await p.locator('input').fill('坡度')
 assert.equal(await p.locator('#results button').count(),3)
 await p.keyboard.press('Escape')
 for(const [query,place] of [
  ['体育馆桥头','南天桥体育馆口'],
  ['一饭桥头','南天桥生活区口'],
  ['网球场桥头','北天桥网球场口'],
  ['二饭桥头','北天桥二饭口'],
  ['北桥梯道','北天桥梯道'],
  ['二饭连接处','二饭门前广场'],
  ['北桥雨棚','北天桥桥面'],
  ['北天桥推车槽','北天桥二饭口'],
  ['A4北门','A4 北阶'],
  ['教学主楼天井','A4 内庭'],
  ['A4A5连廊','A4 与 A5 连廊'],
  ['韵湖北岸','韵湖弧岸'],
  ['图书馆天窗','图书馆采光顶'],
  ['韵湖曲桥','韵湖折桥'],
  ['升旗台','文雍广场旗台'],
  ['音樂廳','音乐厅南阶'],
  ['法学院题字石','法学院题字石'],
  ['露天剧场','B11 露天剧场'],
  ['B3内庭','B3 内庭'],
  ['泳池西侧绿坡','泳池西侧绿坡'],
  ['教学区体育场','南区田径场'],
  ['尚学空间','C11 宿舍'],
  ['书韵香','书韵香咖啡店'],
  ['西三门羽毛球场','西三门羽毛球场'],
 ]){
  await p.locator('input').fill(query)
  const hit=await p.locator('#results button').first().textContent()
  assert(hit.startsWith(place),query+' returned '+hit)
 }
 await p.locator('input').fill('B10')
 await p.keyboard.press('Enter')
 await p.waitForTimeout(1700)
 console.log('after B10',await loc(),await alt())
 xy=await loc()
 await press('w');assert.notEqual(xy,await loc())
 await p.locator('input').fill('大学城南站')
 await p.keyboard.press('Enter')
 await p.waitForTimeout(1900)
 console.log('subway',await loc(),await alt())
 assert.deepEqual(errs,[])
 console.log('PASS')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
