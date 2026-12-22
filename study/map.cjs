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
        'window.view=()=>({p:focus.toArray(),yaw,tilt,range});ready=true')
      res.end(code)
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
    const result = await page.evaluate(() => {
      const c = document.querySelector('canvas')
      const out = [window.view()]
      // Synthetic pointer IDs are not registered in the native capture table.
      c.setPointerCapture = () => {}
      const pointer = (type, id, x, y, button = 0) =>
        c.dispatchEvent(new PointerEvent('pointer' + type, {
          pointerId: id, pointerType: id > 1 ? 'touch' : 'mouse', clientX: x, clientY: y, button
        }))
      for (const button of [0, 2]) {
        pointer('down', 1, 180, 165, button)
        pointer('move', 1, 200, 192, button)
        pointer('up', 1, 200, 192, button)
        out.push(window.view())
      }
      c.dispatchEvent(new WheelEvent('wheel', { clientX: 280, clientY: 210, deltaY: -110 }))
      out.push(window.view())
      pointer('down', 2, 150, 180)
      pointer('down', 3, 320, 180)
      pointer('move', 3, 400, 240)
      pointer('up', 3, 400, 240)
      out.push(window.view())
      pointer('move', 2, 142, 171)
      pointer('cancel', 2, 142, 171)
      out.push(window.view())
      pointer('move', 2, 260, 170)
      for (const key of ['g','w','q','e','r','Home']) {
        window.dispatchEvent(new KeyboardEvent('keydown', { key }))
      }
      out.push(window.view())
      return out
    })
    const [initial, pan, turn, wheel, pinch, finger, end] = result
    assert.notDeepEqual(pan.p, initial.p)
    assert.equal(pan.yaw, initial.yaw)
    assert.notEqual(turn.yaw, pan.yaw)
    assert.notEqual(turn.tilt, pan.tilt)
    assert.deepEqual(turn.p, pan.p)
    assert(wheel.range < turn.range && pinch.range < wheel.range)
    assert.notEqual(pinch.yaw, wheel.yaw)
    assert.notEqual(pinch.tilt, wheel.tilt)
    assert.notDeepEqual(pinch.p, finger.p)
    assert.deepEqual(finger, end)
    assert.deepEqual(errors, [])
    console.log('Map OK: pan, orbit, wheel, two-finger gestures, cancellation, idle keyboard')
  } finally {
    server.close()
    await browser.close()
  }
})().catch(err => {console.error(err); process.exitCode = 1})
