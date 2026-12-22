const { chromium } = require('playwright-core')
const { readFileSync, createReadStream } = require('node:fs')
const { createServer } = require('node:http')
const assert = require('node:assert/strict')

// Expose the camera only in this in-memory copy. Exercise the real module
// and browser event handlers without committing reference screenshots.
;(async () => {
  const browser = await chromium.launch({
    ...(process.env.BROWSER_PATH ? { executablePath: process.env.BROWSER_PATH }
      : { channel: process.env.BROWSER_CHANNEL || 'msedge' }),
    args: ['--enable-unsafe-swiftshader']
  })
  const server = createServer((req, res) => {
    const path = req.url === '/' ? '/index.html' : req.url
    if (!/^\/(vendor\/)?[a-zA-Z0-9.]+\.(html|js|webp|png|gz)$/.test(path)) {
      res.writeHead(404).end()
      return
    }
    const types = { html:'text/html', js:'text/javascript', png:'image/png', webp:'image/webp', gz:'application/gzip' }
    res.setHeader('Content-Type', types[path.split('.').pop()])
    if (path === '/app.js') {
      const code = readFileSync('web/app.js', 'utf8').replace('ready=true',
        'window.contacts=()=>Array.from(pointers.values());window.view=()=>({p:focus.toArray(),yaw,tilt,range,camera:pos.toArray(),direction:cam.getWorldDirection(V()).toArray()});ready=true')
      // Render startup and the first real drag. Check the remaining input
      // sequence against the actual camera without rasterizing every move on CI.
      res.end(code.replace('if(grade&&ready)draw()', 'if(grade&&ready&&!window.skipDraw)draw()'))
    } else {
      createReadStream('web' + path).on('error', () => res.writeHead(404).end()).pipe(res)
    }
  })
  try {
    await new Promise(resolve => server.listen(0, '127.0.0.1', resolve))
    const page = await browser.newPage({ viewport: { width: 560, height: 420 }, hasTouch: true })
    const errors = []
    page.on('pageerror', e => errors.push(e.message.slice(-250)))
    page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text().slice(-250)) })
    await page.goto('http://127.0.0.1:' + server.address().port + '/')
    await page.waitForFunction(() => !document.querySelector('#loading progress'), null, {timeout:120000})
    assert.deepEqual(errors, [])
    assert.equal(await page.locator('#loading').count(), 0)
    assert.equal(await page.locator('button,input,select,textarea,[role=button]').count(), 0)
    // Use native mouse events and the browser capture table, including
    // dragging outside the canvas. No mock setPointerCapture.
    const view = () => page.evaluate(() => window.view())
    const start = await view()
    await page.mouse.move(280,210)
    await page.mouse.down()
    await page.mouse.move(405,265)
    await page.mouse.up()
    await page.evaluate(() => new Promise(done=>requestAnimationFrame(()=>{window.skipDraw=true;done()})))
    const orbit = await view()
    assert.deepEqual(orbit.p,start.p)
    assert(Math.abs(orbit.yaw-start.yaw)>.5)
    assert(orbit.tilt>start.tilt)
    assert.notDeepEqual(orbit.camera,start.camera)
    assert.notDeepEqual(orbit.direction,start.direction)
    assert.equal(orbit.range,start.range)
    await page.mouse.down({button:'right'})
    await page.mouse.move(325,250)
    await page.mouse.up({button:'right'})
    const pan = await view()
    assert.notDeepEqual(pan.p,orbit.p)
    assert.equal(pan.yaw,orbit.yaw)
    assert.equal(pan.tilt,orbit.tilt)
    const client = await page.context().newCDPSession(page)
    const touch = (type, ...points) => client.send('Input.dispatchTouchEvent', {
      type, touchPoints: points.map(([x,y],id)=>({x,y,id:id+1}))
    })
    // One CDP move can span two animation frames. Wait for both native
    // contacts, independently of the camera values under test.
    const movePair = async (...points) => {
      await touch('touchMove', ...points)
      await page.waitForFunction(expected => {
        const actual = window.contacts()
        return actual.length === 2 && expected.every(([x,y],i) =>
          Math.hypot(x-actual[i][0], y-actual[i][1]) < .01)
      }, points)
    }
    await touch('touchStart',[190,200])
    await touch('touchMove',[115,102])
    await touch('touchEnd')
    const single = await view()
    assert(single.yaw>pan.yaw && single.tilt<pan.tilt)
    assert.deepEqual(single.p,pan.p)
    await touch('touchStart',[120,200],[340,200])
    await movePair([140,224],[360,224])
    const moved = await view()
    assert.notDeepEqual(moved.p,single.p)
    assert.equal(moved.yaw,single.yaw)
    assert.equal(moved.tilt,single.tilt)
    assert.equal(moved.range,single.range)
    await movePair([92,175],[410,258])
    const pinch = await view()
    assert(pinch.range<moved.range*.8)
    assert.notEqual(pinch.yaw,moved.yaw)
    assert.equal(pinch.tilt,moved.tilt)
    await touch('touchCancel')
    await page.mouse.move(130,100)
    assert.deepEqual(await view(),pinch)
    await page.mouse.wheel(0,-110)
    await page.waitForFunction(range=>window.view().range<range,pinch.range)
    const wheel = await view()
    await page.keyboard.down('Shift')
    await page.mouse.down()
    await page.mouse.move(145,120)
    await page.mouse.up()
    await page.keyboard.up('Shift')
    const shifted = await view()
    assert.notDeepEqual(shifted.p,wheel.p)
    assert.equal(shifted.yaw,wheel.yaw)
    const last = await page.evaluate(() => {
      for (const key of ['g','w','q','e','r','Home']) {
        window.dispatchEvent(new KeyboardEvent('keydown', { key }))
      }
      return window.view()
    })
    assert.deepEqual(last,shifted)
    // Two successive swipes can turn all the way around. The camera should
    // still point at the same campus location, with no jump at north.
    const sweep = async (x,y,u,v) => {
      await page.mouse.move(x,y)
      await page.mouse.down()
      await page.mouse.move(u,v)
      await page.mouse.up()
    }
    for (let i=0;i<2;i++) await sweep(32,200,464,200)
    const around = await view()
    assert(Math.abs(around.yaw-last.yaw)>2*Math.PI)
    assert.deepEqual(around.p,last.p)
    assert.equal(around.range,last.range)
    await sweep(267,390,267,24)
    const low = await view()
    assert(low.tilt>0 && low.tilt<Math.PI/24)
    await sweep(267,24,267,390)
    const above = await view()
    assert.equal(above.tilt,Math.PI/2)
    assert(above.direction[2]<-.999)
    assert.deepEqual(errors, [])
    console.log('Map OK: native mouse orbit, right/Shift pan, touch orbit, two-finger pan/zoom/twist, cancel, wheel')
  } finally {
    server.close()
    await browser.close()
  }
})().catch(err => {console.error(err); process.exitCode = 1})
