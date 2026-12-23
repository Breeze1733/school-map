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
      // The wire shader is culled at startup. Exercise it once at court level
      // after the input sequence, without rasterizing every move on CI.
      res.end(code.replace('if(grade&&ready)draw()', 'if(grade&&ready&&!window.skipDraw)draw()')
        .replace('ready=true', `window.renderCourt=()=>{
          const nets=scene.getObjectByName('net/网球场')
          let rendered=false
          nets.onAfterRender=()=>{rendered=true}
          focus.set(-150.69,456.08,siteLevel(-150.69,456.08)+1.2)
          yaw=0;tilt=4*deg;range=14;draw()
          return rendered&&nets.material.transparent&&!nets.material.depthWrite
        };window.renderTennis=()=>{
          const gl=renderer.getContext(),pixel=new Uint8Array(4)
          const sample=(x,y,z)=>{
            const p=V(x,y,z).project(cam)
            gl.readPixels(Math.floor((1+p.x)*gl.drawingBufferWidth/2),
              Math.floor((1+p.y)*gl.drawingBufferHeight/2),1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)
            return pixel[0]
          }
          // Face the twin heads on the east sideline. Each recessed lens
          // should be lighter than its own projecting hood in daylight.
          const x=-123.36,y=408.914,h=siteLevel(x,y)+9.72
          focus.set(x,y,h);yaw=PI/2;tilt=deg;range=3.5;draw()
          const lamps=[y-.55,y+.55].map(v=>sample(x,v,h)-sample(x-.18,v,h+.13))
          // Look down at the southern shelters. Test the green passage on
          // both ends of each roof, clear of the central fence.
          const z=siteLevel(-160,416.5)+.22
          focus.set(-160.38,416.5,z);yaw=0;tilt=PI/2;range=43;draw()
          const gaps=[-179.32,-140.56].flatMap(u=>[-1,1].map(side=>
            sample(u,416.5,z+2.48)-sample(u,416.5+side*2.17,z)))
          return {lamps,gaps}
        };window.renderBasketball=()=>{
          const gl=renderer.getContext(),pixel=new Uint8Array(4)
          // Check both the green playing surfaces and the continuous red
          // runout between them, clear of centre lines and goal shadows.
          const h=siteLevel(-316,517)+.2
          focus.set(-316,517,h);yaw=20*deg;tilt=PI/2;range=70;draw()
          const shade=(x,y)=>{
            const p=V(x,y,h).project(cam)
            gl.readPixels(Math.floor((1+p.x)*gl.drawingBufferWidth/2),
              Math.floor((1+p.y)*gl.drawingBufferHeight/2),1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)
            return pixel[1]-pixel[0]
          }
          const courts=[[-342,529.6],[-324,523],[-306,516.4],[-288,509.8]].map(([x,y])=>shade(x,y))
          const aisles=[[-333,526.3],[-315,519.7],[-297,513.1]].map(([x,y])=>shade(x,y))
          // From above one goal, find the orange ring on all four sides.
          const x=-302.798,y=525.295,z=h+3.035
          focus.set(x,y,z);yaw=20*deg;tilt=PI/2;range=2.1;draw()
          const patch=new Uint8Array(7*7*4)
          const rim=[[.23,0],[0,.23],[-.23,0],[0,-.23]].map(([dx,dy])=>{
            const p=V(x+dx,y+dy,z).project(cam)
            gl.readPixels(Math.floor((1+p.x)*gl.drawingBufferWidth/2)-3,
              Math.floor((1+p.y)*gl.drawingBufferHeight/2)-3,7,7,gl.RGBA,gl.UNSIGNED_BYTE,patch)
            let orange=0
            for(let i=0;i<patch.length;i+=4)if(patch[i]-patch[i+1]>45&&patch[i+1]-patch[i+2]>10)orange++
            return orange
          })
          return {courts,aisles,rim}
        };window.renderSouthCourts=()=>{
          // Probe the actual paint on both sides of every court. A missing
          // floor or a strip of terrain cutting through a key must fail.
          const h=siteLevel(-252,44)+.2
          focus.set(-247,43,h);yaw=-.2095;tilt=PI/2;range=110;draw()
          const gl=renderer.getContext(),pixel=new Uint8Array(4)
          const c=Math.cos(.2095),s=Math.sin(.2095)
          const shade=(u,v)=>{
            const p=V(-218.635+c*u-s*v,-91.743+s*u+c*v,h).project(cam)
            gl.readPixels(Math.floor((1+p.x)*gl.drawingBufferWidth/2),
              Math.floor((1+p.y)*gl.drawingBufferHeight/2),1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)
            return pixel[1]-pixel[0]
          }
          const green=[],keys=[]
          for(let row=0;row<3;row++){
            const y=109.28+row*30.21
            for(let col=row;col<5;col++){
              const x=-38.66+col*17.2
              for(const side of [-1,1]){
                green.push(shade(x+4,y+side*4))
                keys.push(shade(x+1,y+side*10.9))
              }
            }
          }
          return {green,keys}
        }
        function readFrame(){
          const gl=renderer.getContext(),w=gl.drawingBufferWidth,h=gl.drawingBufferHeight
          const data=new Uint8Array(w*h*4)
          gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,data)
          return data
        }
        function differentPixels(a,b){
          let changed=0
          for(let i=0;i<a.length;i+=4){
            if(Math.abs(a[i]-b[i])>8||Math.abs(a[i+1]-b[i+1])>8||Math.abs(a[i+2]-b[i+2])>8)changed++
          }
          return changed
        }
        window.geometryStorage=()=>{
          // Count each buffer once, including shared tree templates and
          // the separate indices used while moving. Exclude textures.
          const seen=new Set(),geometry=new Set()
          let bytes=0,saved=0,errors=0
          function add(attr){
            const buffer=attr.array.buffer
            if(!seen.has(buffer)){seen.add(buffer);bytes+=buffer.byteLength}
          }
          for(const obj of scene.children){
            const g=obj.geometry
            if(!g||!g.attributes.kind||geometry.has(g))continue
            geometry.add(g)
            const {position,normal,kind}=g.attributes
            if(!normal.normalized||kind.normalized||normal.data!==kind.data||
               !(normal.array instanceof Int16Array)||normal.count!==position.count)errors++
            for(const attr of Object.values(g.attributes))add(attr)
            // Previously a float3 normal plus a byte selector per vertex.
            saved+=13*position.count-normal.array.byteLength
            for(const index of [g.index,obj.userData.distant]){
              if(!index)continue
              add(index)
              const small=position.count<=65535
              if(index.array.BYTES_PER_ELEMENT!==(small?2:4))errors++
              for(let i=0;i<index.count;i++)if(index.array[i]>=position.count)errors++
              saved+=4*index.count-index.array.byteLength
            }
          }
          return {bytes,saved,errors}
        }
        window.renderRegion=()=>{
          clearTimeout(settle);settle=0
          const {mesh,cells}=region,select=selectRegion
          const all=[{start:0,count:mesh.geometry.attributes.position.count}]
          const results=[]
          function frame(){
            scene.userData.last=null
            draw()
            return readFrame()
          }
          try{
            for(const [x,y,z,a,b,r] of [[-64,75,7,-23,32,920],[-920,650,5,282,18,340]]){
              focus.set(x,y,z);yaw=a*deg;tilt=b*deg;range=r
              selectRegion=select
              const filtered=frame()
              const groups=mesh.geometry.groups
              const calls=groups.filter(g=>g.count).length
              const shadow=groups.reduce((n,g)=>n+g.sunCount/3,0)
              const tiles=cells.filter(cell=>viewFrustum.intersectsBox(cell.box)).length
              selectRegion=()=>setRanges(mesh,all,all)
              const changed=differentPixels(filtered,frame())
              // Ensure these views actually contain the regional skyline.
              selectRegion=()=>setRanges(mesh,[],[])
              const lost=differentPixels(filtered,frame())
              results.push({calls,tiles,shadow,changed,lost})
            }
            return results
          }finally{
            selectRegion=select
            scene.userData.last=null
          }
        }
        // Compare each fitting with its neighbouring soffit in the same frame.
        function lensBrightness(point){
          const p=point.project(cam),gl=renderer.getContext(),patch=new Uint8Array(36)
          if(max(abs(p.x),abs(p.y),abs(p.z))>=1)throw Error('lamp outside frame')
          gl.readPixels(Math.floor((1+p.x)*gl.drawingBufferWidth/2)-1,
            Math.floor((1+p.y)*gl.drawingBufferHeight/2)-1,3,3,gl.RGBA,gl.UNSIGNED_BYTE,patch)
          let peak=0
          for(let i=0;i<36;i+=4)peak=max(peak,patch[i]+patch[i+1]+patch[i+2])
          return peak/3
        }
        // Section through both north wall runs and the notch. The sheet
        // gives independent Y coordinates at the base and upper storey.
        window.lectureSection=()=>{
          const floor=grade.floors['block/学术大讲堂']
          const errors=[]
          yaw=PI
          for(const [x,lower,upper] of [[65,88.016,92.03],[85.6,87.213,91.227],[103,88.016,92.03]]){
            for(const [y,z] of [[lower,1.4],[upper,10]]){
              focus.set(x,y,floor+z);tilt=atan2(1,6);range=hypot(1,6);orient()
              errors.push(pick(innerWidth/2,innerHeight/2).distanceTo(focus))
            }
          }
          return errors
        }
        window.renderLectureEntry=()=>{
          const {base,foot,head,rise,count}=grade.lectureEntry
          // Force a low orbit along the flight and over the landing.
          const clearance=[]
          yaw=PI;tilt=0;range=4
          for(let i=0;i<=count;i++){
            const y=foot-(i+.5)*(foot-head)/count
            focus.set(49,y-range,0);orient()
            clearance.push(pos.z-base-min(count,i+1)*rise)
          }
          // Project both rows from outside the roof. Compare each lens to
          // the adjacent soffit to catch a covered fitting or a solid wall.
          focus.set(48.91,82,base+5);tilt=-atan2(3,15);range=hypot(3,15);draw()
          const z=grade.floors['block/学术大讲堂']+7.71-.156
          const bright=(x,y)=>lensBrightness(V(x,y,z))
          const lights=[]
          for(const x of [46.59,51.23])for(let i=0;i<8;i++){
            const y=77.4+(i+1.5)*1.46
            lights.push(bright(x,y)-bright(x+.68,y))
          }
          // Aim from a single eye below the soffit at each tread centre.
          const errors=[]
          for(let i=0;i<count;i++){
            const y=foot-(i+.5)*(foot-head)/count
            const z=base+(i+1)*rise
            focus.set(49,y,z)
            tilt=atan2(base+5.35-z,93-y)
            range=hypot(base+5.35-z,93-y)
            orient()
            errors.push(pick(innerWidth/2,innerHeight/2).distanceTo(focus))
          }
          return {lights,clearance:[min(...clearance),max(...clearance)],treads:errors.length,error:max(...errors)}
        }
        window.renderLectureHall=()=>{
          const base=grade.floors['block/学术大讲堂']
          const gl=renderer.getContext(),pixel=new Uint8Array(4)
          function sample(x,y,z){
            const p=V(x,y,base+z).project(cam)
            gl.readPixels(Math.floor((1+p.x)*gl.drawingBufferWidth/2),
              Math.floor((1+p.y)*gl.drawingBufferHeight/2),1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)
            return pixel[0]-pixel[2]
          }
          // Pond-side view of the curved wall. Compare both openings
          // with adjacent red panels on their respective chords.
          focus.set(70,44.1,base+8.5);yaw=0;tilt=0;range=16;draw()
          const vertical=sample(68.8,44.2,10.8)-sample(69.65,44.12,10.8)
          const horizontal=sample(73.54,44.07,9.7)-sample(73.54,44.03,8.77)
          // Look across the corner to check the glazed return and both
          // vertical screens, clear of the foreground tree crowns.
          focus.set(87,52,base+13);yaw=-22*deg;range=26;draw()
          const glass=[[78.88,47.88],[79.13,49.56],[95.17,53.7],[96.57,53.7],[97.96,53.7]]
          return {vertical,horizontal,wall:sample(92,53.84,12.4),
            glass:glass.map(([x,y])=>sample(x,y,13.36))}
        }
        window.checkPicking=()=>{
          // A single material makes Three scan the entire original mesh,
          // independent of the most recent camera and shadow groups.
          const targets=scene.children.filter(o=>o.name.startsWith('block/')||
            o.name==='deck/北天桥'||o.name==='deck/南天桥').map(o=>
              new T.Mesh(o.geometry,Array.isArray(o.material)?o.material[0]:o.material))
          const proto=T.Ray.prototype,intersect=proto.intersectTriangle
          let triangles=0,fast=0,full=0,probes=0,inside=0,hits=0,error=0
          proto.intersectTriangle=function(a,b,c,backface,point){
            triangles++
            return intersect.call(this,a,b,c,backface,point)
          }
          function probe(dx=0,dy=0){
            const x=innerWidth/2+dx,y=innerHeight/2+dy
            triangles=0
            const actual=pick(x,y)
            fast+=triangles
            triangles=0
            let expected=onPlane(x,y,focus.z)
            for(let i=0;i<3;i++)expected=onPlane(x,y,viewBase(expected.x,expected.y))
            const nearest=ray.intersectObjects(targets,false)[0]
            full+=triangles
            if(nearest&&nearest.distance<pos.distanceTo(expected)){
              const box=nearest.object.geometry.boundingBox
              // A box exit farther than the terrain must not mask a nearer wall.
              if(box.containsPoint(pos)&&ray.ray.intersectBox(box,V()).distanceTo(pos)>pos.distanceTo(expected))inside++
              expected=nearest.point
              hits++
            }
            error=max(error,expected.distanceTo(actual))
            probes++
            return expected.toArray()
          }
          try{
            // Include courtyards and gaps where the ground should win.
            for(const obj of targets){
              obj.geometry.boundingBox.getCenter(focus)
              yaw=0;tilt=PI/2;range=100;orient()
              probe()
            }
            for(const [x,y,z,a,b,r] of [
              [-615,275,18,0,90,64],[-480,310,9,0,22,6],[-575,361,16,3,44,10],
              [-57,35,20,42,30,85],[-64,75,7,-23,32,920],
              [-231.31798,516.34284,6,20,65,24],[-296.46363,151.69303,6,0,90,3]
            ]){
              focus.set(x,y,z);yaw=a*deg;tilt=b*deg;range=r;orient()
              probe();probe(-96,-53);probe(72,42)
            }
            // Leave the camera inside C7's bounds for a real, off-axis
            // wheel gesture. Use the reference intersection as its pivot.
            focus.set(-615,275,18);yaw=34*deg;tilt=27*deg;range=12;orient()
            const pivot=probe(-96,-53)
            const cached=zoomTargets.filter(o=>o.levels)
            const bytes=cached.reduce((n,o)=>n+o.levels.reduce((s,l)=>s+l.byteLength,0),0)
            return {targets:targets.length,cached:cached.length,bytes,probes,inside,hits,error,fast,full,pivot}
          }finally{
            proto.intersectTriangle=intersect
          }
        }
        window.renderOcclusion=()=>{
          clearTimeout(settle);settle=0
          const filter=occludedView,reset=renderer.info.autoReset
          const unfiltered=(camera,view)=>view
          // Rebuild sunlight for each reference, then count the real
          // camera submissions separately with that same cached shadow.
          function frame(select,moving){
            occludedView=select
            settle=0
            scene.userData.last=null
            renderer.info.reset()
            draw()
            const fresh=renderer.info.render.triangles
            renderer.info.reset()
            draw()
            const shadow=fresh-renderer.info.render.triangles
            if(moving){
              settle=1
              renderer.info.reset()
              draw()
            }
            const {triangles,calls}=renderer.info.render
            return {pixels:readFrame(),stats:{triangles,calls,shadow}}
          }
          const results=[]
          try{
            renderer.info.autoReset=false
            for(const [name,x,y,z,a,b,r,moving] of [
              ['C7 north',-561.4,333.8,7.6,24,8,4.7,false],
              ['C7 reverse',-561.4,333.8,7.6,204,8,4.7,true],
              ['C8 roofline',-561.4,333.8,27,24,8,4.7,true],
              ['C6 court',-480,310,9,0,8,5,false],
              ['lecture hall',50,120,9,166,9,6,false]
            ]){
              focus.set(x,y,z);yaw=a*deg;tilt=b*deg;range=r
              // Let the library's one-off reflection finish before counting.
              settle=0
              draw()
              const visible=frame(filter,moving),full=frame(unfiltered,moving)
              const changed=differentPixels(visible.pixels,full.pixels)
              results.push({name,visible:visible.stats,full:full.stats,changed,moving})
            }
            return results
          }finally{
            renderer.info.autoReset=reset
            occludedView=filter
            settle=0
            scene.userData.last=null
          }
        }
        window.renderBuildings=()=>{
          clearTimeout(settle);settle=0
          const select=selectBuildings
          // Reference the previous whole-mesh sphere test at the same
          // detail level, including its independent directional shadow.
          function complete(camera,view,shadow){
            for(const mesh of buildings){
              const full=[{start:0,count:mesh.geometry.index.count}]
              setRanges(mesh,view.intersectsObject(mesh)?full:[],shadow?.intersectsObject(mesh)?full:[])
            }
          }
          function frame(filter,moving){
            selectBuildings=filter
            settle=moving?1:0
            if(!moving)scene.userData.last=null
            draw()
            const stats={faces:0,shadow:0,calls:0}
            for(const mesh of buildings)for(const group of mesh.geometry.groups){
              if(group.count)stats.calls++
              stats.faces+=group.count/3
              stats.shadow+=group.sunCount/3
            }
            return {pixels:readFrame(),stats}
          }
          const results=[]
          const original=buildings.map(mesh=>mesh.geometry.index)
          try{
            focus.set(-64,75,7);yaw=-23*deg;tilt=32*deg;range=920
            for(const moving of [false,true]){
              const filtered=frame(select,moving),reference=frame(complete,moving)
              const changed=differentPixels(filtered.pixels,reference.pixels)
              results.push({visible:filtered.stats,full:reference.stats,changed})
            }
            const restored=buildings.every((mesh,i)=>mesh.geometry.index===original[i])
            // Inside the C7 wing the near plane slices through the box.
            // Then aim at the roof with no previous render groups at all.
            const g=scene.getObjectByName('block/C7 宿舍').geometry
            focus.set(-615,275,18);yaw=0;tilt=PI/2;range=4;orient()
            cam.near=.12;cam.updateProjectionMatrix()
            const view=new T.Frustum().setFromProjectionMatrix(new T.Matrix4().multiplyMatrices(
              cam.projectionMatrix,cam.matrixWorldInverse))
            const inside=buildingRanges(g,view,pos)
            g.clearGroups()
            range=64;orient()
            // The south wing has its own slab datum. Pick the finish
            // on top of the structural roof.
            const roof=pick(innerWidth/2,innerHeight/2).z-grade.wings['block/C7 宿舍'][6][1]
            return {results,restored,inside:inside.length===1&&inside[0].count===g.index.count,roof}
          }finally{
            selectBuildings=select
            settle=0
            scene.userData.last=null
          }
        };window.renderGround=()=>{
          // Compare the filtered draws against every triangle, including a
          // fresh shadow pass. Count the ranges Three actually submitted.
          clearTimeout(settle);settle=0
          const meshes=new Set(groundLayers.map(layer=>layer.mesh))
          const direct=renderer.renderBufferDirect,select=selectGround
          const all={intersectsBox:()=>true}
          const results=[]
          let stats
          renderer.renderBufferDirect=function(camera,s,g,m,obj,group){
            if(meshes.has(obj)&&group.count){
              if(camera===cam){
                stats.calls++
                stats.faces+=group.count/3
              }else if(camera===sun.shadow.camera)stats.shadow+=group.count/3
            }
            return direct.apply(this,arguments)
          }
          function frame(){
            stats={calls:0,faces:0,shadow:0}
            scene.userData.last=null
            draw()
            return readFrame()
          }
          try{
            for(const [x,y,z,a,b,r] of [[-112,26,6,0,65,62],[-561.4,333.8,7.6,24,8,4.7]]){
              focus.set(x,y,z);yaw=a*deg;tilt=b*deg;range=r
              selectGround=select
              const filtered=frame(),visible=stats
              selectGround=()=>select(all,all)
              const reference=frame()
              const changed=differentPixels(filtered,reference)
              results.push({visible,full:stats,changed})
            }
            const total=groundLayers.reduce((n,{mesh})=>n+mesh.geometry.index.count/3,0)
            return {results,total}
          }finally{
            renderer.renderBufferDirect=direct
            selectGround=select
            scene.userData.last=null
          }
        };window.renderFoliage=()=>{
          // Compare the same courtyard with and without frustum rejection.
          // Include an orbit and a shadow refresh so stale instance lists
          // cannot pass by drawing the previous frame again.
          clearTimeout(settle);settle=0
          focus.set(-561.4,333.8,7.6);yaw=24*deg;tilt=8*deg;range=4.7
          const plants=scene.children.filter(o=>o.isInstancedMesh)
          const versions=()=>plants.reduce((total,o)=>total+o.instanceMatrix.version,0)
          const select=selectFoliage
          function frame(){
            scene.userData.last=null
            draw()
            return readFrame()
          }
          const first=frame()
          const active=plants.filter(o=>o.visible&&o.count)
          const count=active.reduce((n,o)=>n+o.count,0)
          const version=versions()
          draw()
          const changed=versions()-version
          yaw+=PI;draw();yaw=24*deg
          const returned=differentPixels(first,frame())
          try{
            // Simulate dropping every caster behind the camera. A real
            // shadow must disappear from otherwise visible paving.
            selectFoliage=view=>select(view,view)
            const lost=differentPixels(first,frame())
            const all={intersectsBox:()=>true}
            selectFoliage=()=>select(all,all)
            const full=differentPixels(first,frame())
            const total=plants.reduce((n,o)=>n+(o.visible?o.count:0),0)
            return {batches:active.length,count,total,changed,returned,lost,full}
          }finally{
            selectFoliage=select
            scene.userData.last=null
          }
        };window.renderPlaza=()=>{
          // Look down below the canopy. Probe the pale inlay, the darker
          // surround and one board on each side of every table.
          const gl=renderer.getContext(),pixel=new Uint8Array(4)
          function sample(x,y,h){
            const p=V(x,y,siteLevel(x,y)+.155+h).project(cam)
            gl.readPixels(Math.floor((1+p.x)*gl.drawingBufferWidth/2),
              Math.floor((1+p.y)*gl.drawingBufferHeight/2),1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)
            return Array.from(pixel).slice(0,3)
          }
          const settings=[]
          for(const [y,cols] of [[325.86,[0,1,2,3]],[333.89,[0,1,3]],[342.43,[1,2]]]){
            for(const i of cols){
              const x=[-570.87,-561.41,-551.95,-542.43][i]
              focus.set(x,y,siteLevel(x,y)+.915);yaw=0;tilt=PI/2;range=2.7;draw()
              const top=sample(x,y,.76),rim=sample(x+(i===1?.77:.71),y,.76)
              const seats=[-1,1].map(s=>sample(x,y+s*1.26,.45))
              settings.push({top,rim,seats})
            }
          }
          return settings
        };window.renderTables=()=>{
          const gl=renderer.getContext(),pixel=new Uint8Array(4)
          const nets=scene.getObjectByName('net/C10 南乒乓球区')
          const y=466.686, xs=[-445.126,-441.113,-437.099,-433.085,-429.071,-425.057]
          function project(x,z,v=y){
            const p=V(x,v,z).project(cam)
            return [Math.floor((1+p.x)*gl.drawingBufferWidth/2),Math.floor((1+p.y)*gl.drawingBufferHeight/2)]
          }
          function sample(x,v,z){
            gl.readPixels(...project(x,z,v),1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)
            return Array.from(pixel)
          }
          const tops=[],pads=[],bindings=[]
          for(const [i,x] of xs.entries()){
            if(i%3===0){
              const cx=xs[i+1]
              focus.set(cx,y,siteLevel(cx,y)+.915);yaw=0;tilt=PI/2;range=10;draw()
            }
            const h=siteLevel(x,y)+.915
            for(const s of [-1,1]){
              for(const dx of [-.4,.4]){
                const [r,,b]=sample(x+dx,y+s*.8,h)
                tops.push(b-r)
              }
              const [r,,b]=sample(x,y+s*2.6,h-.76)
              pads.push(r-b)
            }
            let delta=0
            for(const dx of [-.6,-.3,.3,.6]){
              const tape=Math.max(...[-.02,0,.02].map(d=>sample(x+dx,y+d,h+.1525)[0]))
              delta+=tape-sample(x+dx,y+.4,h)[0]
            }
            bindings.push(delta/4)
          }
          // Compare the same strip with and without the net. Both dark
          // strands and unobscured gaps must survive the close-up pass.
          const x=xs[3],z=siteLevel(x,y)+.99
          focus.set(x,y,z);tilt=23*deg;range=2.2;draw()
          const [u,v]=project(x+.35,z)
          const strip=()=>{
            const data=new Uint8Array(100*12*4)
            gl.readPixels(u-50,v-6,100,12,gl.RGBA,gl.UNSIGNED_BYTE,data)
            return data
          }
          const on=strip()
          nets.material.visible=false
          draw()
          const off=strip()
          nets.material.visible=true
          let strands=0,gaps=0
          for(let i=2;i<off.length;i+=4){
            if(off[i]-on[i]>12)strands++
            if(Math.abs(off[i]-on[i])<3)gaps++
          }
          return {tops,pads,bindings,strands,gaps}
        };window.renderDormCourts=(south=false)=>{
          const gl=renderer.getContext(),pixel=new Uint8Array(4)
          const fields=[],tapes=[],gaps=[]
          const nets=scene.getObjectByName(south?'net/C7 至 C9 羽毛球场':'net/C9 与 C11 羽毛球场')
          let rendered=false
          nets.onAfterRender=()=>{rendered=true}
          const sample=(x,y,z)=>{
            const p=V(x,y,z).project(cam)
            gl.readPixels(Math.floor((1+p.x)*gl.drawingBufferWidth/2),
              Math.floor((1+p.y)*gl.drawingBufferHeight/2),1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)
            return Array.from(pixel)
          }
          const rows=south?[
            [343.8075,[-597.535,-589.851,-582.282]],
            [344.954,[-500.631,-492.603,-484.461,-476.319,-468.291,-460.149,-452.122,-443.98]],
            [401.9495,[-499.025,-490.998,-482.856,-474.714,-466.686,-458.544,-450.516,-442.374]]
          ]:[
            [462.3855,[-490.08,-482.053,-473.911,-465.768,-457.741]],
            [463.647,[-584.003,-575.86,-567.718,-559.691,-551.548]]
          ]
          for(const [y,xs] of rows){
            // Stay inside the visible band between the two lines of tree crowns.
            const shaded=south&&y>400
            const depths=shaded?[-1.4,-.8,.8,1.4]:[-5,-3,3,5]
            for(const [i,x] of xs.entries()){
              if(shaded){
                // Inspect each court from below the overhanging canopies.
                focus.set(x,y,siteLevel(x,y)+.2);yaw=0;tilt=PI/2;range=6.9;draw()
              }else if(!i||(xs.length===8&&i===4)){
                const cx=xs.length===8?(xs[i]+xs[i+3])/2:xs[Math.floor(xs.length/2)]
                focus.set(cx,y,siteLevel(cx,y)+.2);yaw=0;tilt=PI/2;range=south?27:31;draw()
              }
              const h=siteLevel(x,y)+.2
              // Probe both halves and, where visible, the outer corners
              // where the old underlay broke through the playing surface.
              for(const dx of [-2,-1,1,2])for(const dy of depths){
                const [r,,b]=sample(x+dx,y+dy,h)
                fields.push(b-r)
              }
              if(i){
                const u=(x+xs[i-1])/2
                const [r,,b]=sample(u,y+(shaded?1:3),siteLevel(u,y)+.2)
                gaps.push(r-b)
              }
              let delta=0
              for(let j=-6;j<=6;j++){
                const u=x+j*.35
                const binding=Math.max(...[-.06,0,.06].map(d=>sample(u,y+d,h+1.54)[0]))
                delta+=binding-sample(u,y+.45,h)[0]
              }
              tapes.push(delta/13)
            }
          }
          return {fields,tapes,gaps,wire:rendered&&nets.material.transparent&&!nets.material.depthWrite}
        };window.renderWestCourts=()=>{
          const gl=renderer.getContext(),pixel=new Uint8Array(4)
          const courts=[],ends=[],tapes=[]
          const nets=scene.getObjectByName('net/西三门羽毛球场')
          let rendered=false
          nets.onAfterRender=()=>{rendered=true}
          for(const x of [-566,-546]){
            const h=siteLevel(x,402)+.2
            focus.set(x,402,h);yaw=0;tilt=PI/2;range=21;draw()
            const sample=(u,v,z=h)=>{
              const p=V(u,v,z).project(cam)
              gl.readPixels(Math.floor((1+p.x)*gl.drawingBufferWidth/2),
                Math.floor((1+p.y)*gl.drawingBufferHeight/2),1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)
              return Array.from(pixel)
            }
            for(const y of [394,402,410]){
              for(const side of [-1,1]){
                const [r,,b]=sample(x+side*4,y+1)
                const [red,,blue]=sample(x+side*7.25,y)
                courts.push(b-r)
                ends.push(red-blue)
              }
              // Compare the projected top binding with the blue floor.
              let contrast=0
              for(let i=-4;i<=4;i++){
                const v=y+.4*i
                const tape=Math.max(...[-.03,0,.03].map(d=>sample(x+d,v,h+1.53)[0]))
                contrast+=tape-sample(x+.4,v)[0]
              }
              tapes.push(contrast/9)
            }
          }
          return {courts,ends,tapes,wire:rendered&&nets.material.transparent&&!nets.material.depthWrite}
        };window.renderVolleyball=()=>{
          const z=siteLevel(-477,254)+.2
          const gl=renderer.getContext(),pixel=new Uint8Array(4)
          const sample=(x,y,h=0)=>{
            const p=V(x,y,z+h).project(cam)
            gl.readPixels(Math.floor((1+p.x)*gl.drawingBufferWidth/2),
              Math.floor((1+p.y)*gl.drawingBufferHeight/2),1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)
            return pixel[1]-pixel[0]
          }
          const nets=scene.getObjectByName('net/C6 南排球场')
          let rendered=false
          nets.onAfterRender=()=>{rendered=true}
          focus.set(-477,254,z);yaw=0;tilt=PI/2;range=57;draw()
          const fields=[],ends=[]
          for(const x of [-501.09,-477.01,-452.92])for(const side of [-1,1]){
            fields.push(sample(x+side*5,255.5))
            ends.push(sample(x+side*10.4,255.5))
          }
          // The fence openings line up with the short paved links. Probe
          // between the beds and compare to the planting just to the east.
          // Look below the street tree crowns. Average a strip across
          // each entrance and the adjacent hedge to avoid sampling one leaf.
          const gaps=[-510.15,-492.03,-486.07,-467.95,-461.93].map(x=>{
            focus.set(x+.85,262.3,z);range=3.2;draw()
            let contrast=0
            for(let i=-4;i<=4;i++){
              const y=262.3+i*.09
              contrast+=sample(x+1.85,y,.62)-sample(x,y)
            }
            return contrast/9
          })
          return {fields,ends,gaps,wire:rendered&&nets.material.transparent&&!nets.material.depthWrite}
        };window.renderHotel=()=>{
          const h=siteLevel(-54,761),gl=renderer.getContext(),pixel=new Uint8Array(4)
          const sample=(x,y,z)=>{
            const p=V(x,y,h+z).project(cam)
            gl.readPixels(Math.floor((1+p.x)*gl.drawingBufferWidth/2),
              Math.floor((1+p.y)*gl.drawingBufferHeight/2),1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)
            return Array.from(pixel)
          }
          focus.set(-54,761,h+.115);yaw=0;tilt=PI/2;range=31;draw()
          // A continuous transect must stay bright cyan, even where the
          // shared water shader would otherwise draw ten dark lane lines.
          const water=Array.from({length:201},(_,i)=>sample(-64+i*.1,761,.115))
          focus.set(-55,801,h+.22);range=42;draw()
          const courts=[-64.3,-45.7].flatMap(x=>[-1,1].map(s=>{
            // The hotel shades the northeast runout. Compare channel
            // differences across a patch to allow for that cooler light.
            let court=0,edge=0
            for(const dx of [-.3,0,.3])for(const dy of [-.3,0,.3]){
              const [r,,b]=sample(x+2+dx,801+s*4+dy,.22)
              const [red,green,blue]=sample(x+2+dx,801+s*14+dy,.22)
              court+=b-r
              edge+=green-(red+blue)/2
            }
            return [court/9,edge/9]
          }))
          return {cyan:Math.min(...water.map(([r,g,b])=>b-r)),green:Math.min(...water.map(p=>p[1])),courts}
        };window.renderPool=()=>{
          // Sample the actual framebuffer. Missing refraction code or a
          // deck spanning the water must not pass on draw submission alone.
          const x=-165.1,y=357.3,h=siteLevel(x,y)+.21
          focus.set(x,y,h);yaw=0;tilt=PI/2;range=21;draw()
          const gl=renderer.getContext(),w=gl.drawingBufferWidth
          const row=new Uint8Array(4*w)
          gl.readPixels(0,gl.drawingBufferHeight>>1,w,1,gl.RGBA,gl.UNSIGNED_BYTE,row)
          const green=u=>row[4*Math.floor((1+V(u,y,h).project(cam).x)*.5*w)+1]
          return Array.from({length:10},(_,i)=>{
            // Off-axis rays reach the stripe beyond the surface sample.
            // Invert the shader's flat-water projection to first order.
            const dx=(i-4.5)*2.5
            const u=x+dx/(1+1.36*.75/Math.sqrt(range**2+dx**2*(1-.75**2)))
            return (green(u-.55)+green(u+.55))/2-green(u)
          })
        };window.renderGym=()=>{
          const h=siteLevel(-197.19,243.52)
          focus.set(-197.19,243.52,h+20);yaw=0;tilt=PI/2;range=115;draw()
          // Look for the amber panes around each projected midpoint.
          // Some pixels hit the transverse ribs, so sample a small patch.
          const gl=renderer.getContext(),patch=new Uint8Array(7*7*4)
          return [[-179,243.52],[-197.19,266],[-212,243.52],[-197.19,221]].map(([x,y])=>{
            const p=V(x,y,h+22.5).project(cam)
            gl.readPixels(Math.floor((1+p.x)*gl.drawingBufferWidth/2)-3,
              Math.floor((1+p.y)*gl.drawingBufferHeight/2)-3,7,7,gl.RGBA,gl.UNSIGNED_BYTE,patch)
            let amber=0
            for(let i=0;i<patch.length;i+=4)if(patch[i]-patch[i+2]>28)amber++
            return amber
          })
        };window.renderGarden=()=>{
          // Look squarely at the crescent and folded sail from the gym forecourt.
          const x=-137.25,y=293.5,h=siteLevel(x,y),angle=8*deg
          focus.set(x,y,h+2.65);yaw=-angle;tilt=3*deg;range=9;draw()
          const gl=renderer.getContext(),patch=new Uint8Array(5*5*4)
          function green(u,v,z){
            const p=V(x+u*Math.cos(angle)-v*Math.sin(angle),y+u*Math.sin(angle)+v*Math.cos(angle),h+z).project(cam)
            gl.readPixels(Math.floor((1+p.x)*gl.drawingBufferWidth/2)-2,
              Math.floor((1+p.y)*gl.drawingBufferHeight/2)-2,5,5,gl.RGBA,gl.UNSIGNED_BYTE,patch)
            let sum=0
            for(let i=1;i<patch.length;i+=4)sum+=patch[i]
            return sum/25
          }
          const plinth=green(0,-.82,.45)
          return [green(-1.95,-.49,3.12)-plinth,green(.04,-.62,3.53)-plinth]
        };window.renderAnnex=()=>{
          // Compare every pane with the adjacent dark roof. A missing
          // window or a roof slab covering the glazing must fail.
          const x=-127.41,y=380.2,h=siteLevel(-132,380)
          focus.set(x,y,h+5.65);yaw=-PI/2;tilt=PI/2;range=11;draw()
          const gl=renderer.getContext(),patch=new Uint8Array(3*3*4)
          function blue(u,v,z){
            const p=V(u,v,h+z).project(cam)
            gl.readPixels(Math.floor((1+p.x)*gl.drawingBufferWidth/2)-1,
              Math.floor((1+p.y)*gl.drawingBufferHeight/2)-1,3,3,gl.RGBA,gl.UNSIGNED_BYTE,patch)
            let sum=0
            for(let i=2;i<patch.length;i+=4)sum+=patch[i]
            return sum/9
          }
          const bars=[376.433,377.007,377.58,378.154,378.842,379.415,379.989,380.562,
            381.25,381.823,382.397,382.97,383.544,384.002]
          return bars.slice(1).map((b,i)=>{
            const v=(b+bars[i])/2
            return blue(x,v,5.645)-blue(x-1,v,5.15)
          })
        };window.southCanopy=()=>{
          // Sample both leaves between seams at three cross sections of the
          // road span. The grey deck under a missing panel is nearly neutral.
          const z=grade.thresholds['deck/南天桥']+6.1
          focus.set(-294.09,150.41,z+4);yaw=0;tilt=PI/2;range=24;draw()
          const gl=renderer.getContext(),patch=new Uint8Array(5*5*4)
          return [[-287.559,144.732],[-285.730,148.289],[-295.035,148.648],
            [-293.146,152.174],[-302.417,152.696],[-300.465,156.187]].map(([x,y],i)=>{
            const p=V(x,y,z+(i%2?3.73:4.15)).project(cam)
            gl.readPixels(Math.floor((1+p.x)*gl.drawingBufferWidth/2)-2,
              Math.floor((1+p.y)*gl.drawingBufferHeight/2)-2,5,5,gl.RGBA,gl.UNSIGNED_BYTE,patch)
            let blue=0
            for(let j=0;j<patch.length;j+=4)blue+=patch[j+2]-patch[j]
            return blue/25
          })
        };window.bridgeAnchors=()=>{
          // Aim straight down at the north ramp, covered span and south
          // crossing. The selected point should follow the walking deck.
          function over(x,y){
            const ground=siteLevel(x,y)
            focus.set(x,y,ground);yaw=0;tilt=PI/2;range=24;orient()
            const hit=pick(innerWidth/2,innerHeight/2)
            return [hit.z,hit.z-ground]
          }
          const ramp=over(-168.21423,499.73542),span=over(-231.31798,516.34284)
          const crest=over(-277.8,142.02),west=over(-341.88,178.62)
          const south=over(-296.46363,151.69303)
          // Starting under the span, a downward ray must still reach the street.
          range=3;orient()
          const below=pick(innerWidth/2,innerHeight/2).z-focus.z
          return {ramp,span,south,crest,west,below,d4:grade.thresholds['deck/南天桥'],base:grade.thresholds['deck/北天桥']}
        };window.renderTerrace=()=>{
          // Start the camera over the hidden cut beneath the upper deck.
          const deck=grade.floors['block/游泳场配楼']+.3
          focus.set(-164,395,siteLevel(-164,392));yaw=0;tilt=0;range=4;orient()
          const clearance=pos.z-deck
          const h=siteLevel(-134,398)
          focus.set(-134.29,395.77,h+3.82);yaw=0;tilt=PI/2;range=25;draw()
          const gl=renderer.getContext(),patch=new Uint8Array(5*5*4)
          function red(x,y,z){
            const p=V(x,y,h+z).project(cam)
            gl.readPixels(Math.floor((1+p.x)*gl.drawingBufferWidth/2)-2,
              Math.floor((1+p.y)*gl.drawingBufferHeight/2)-2,5,5,gl.RGBA,gl.UNSIGNED_BYTE,patch)
            let sum=0
            for(let i=0;i<patch.length;i+=4)sum+=patch[i]
            return sum/25
          }
          const contrast=Array.from({length:6},(_,i)=>{
            const x=-145.62+(i+.45)*22.66/6
            return red(x,395.77,3.82)-red(x,400,.22)
          })
          return {clearance,contrast}
        };ready=true`))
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
    assert(await page.evaluate(()=>window.renderCourt()))
    const tennis = await page.evaluate(()=>window.renderTennis())
    assert(tennis.lamps.every(delta=>delta>40), 'tennis lenses ' + tennis.lamps)
    assert(tennis.gaps.every(delta=>delta>40), 'tennis passages ' + tennis.gaps)
    const basketball = await page.evaluate(()=>window.renderBasketball())
    assert(basketball.courts.every(d=>d>30), 'basketball courts ' + basketball.courts)
    assert(basketball.aisles.every(d=>d< -30), 'basketball runout ' + basketball.aisles)
    assert(basketball.rim.every(n=>n>=8), 'basketball rim ' + basketball.rim)
    const south = await page.evaluate(()=>window.renderSouthCourts())
    assert(south.green.length===24 && south.green.every(d=>d>28), 'south courts ' + south.green)
    assert(south.keys.length===24 && south.keys.every(d=>d< -30), 'south keys ' + south.keys)
    const storage = await page.evaluate(()=>window.geometryStorage())
    console.log('Geometry buffers',JSON.stringify(storage))
    assert(storage.errors===0 && storage.saved>45000000,'packed attributes and index bounds')
    const region = await page.evaluate(()=>window.renderRegion())
    console.log('Regional batches',JSON.stringify(region))
    for(const {calls,tiles,changed,lost} of region){
      assert(calls>0 && calls*3<tiles,'regional draw count')
      assert(changed<16 && lost>1000,'regional framebuffer')
    }
    assert(region[1].shadow>0,'regional shadow casters')
    const blocks = await page.evaluate(()=>window.renderBuildings())
    console.log('Building culling',JSON.stringify(blocks))
    assert(blocks.restored&&blocks.inside,'full building index and near-plane fallback')
    assert(Math.abs(blocks.roof-24.035)<.01,'C7 roof anchor ' + blocks.roof)
    for(const [i,{visible,full,changed}] of blocks.results.entries()){
      assert(visible.faces>0 && visible.faces<full.faces*(i ? .95 : .7),'building visibility')
      assert(visible.calls<2*full.calls && changed<64,'building framebuffer and draw calls')
      if(!i)assert(visible.shadow>0 && visible.shadow<full.shadow*.7,'building shadows')
    }
    const picks = await page.evaluate(()=>window.checkPicking())
    console.log('Zoom picking',JSON.stringify(picks))
    assert(picks.targets===picks.cached && picks.bytes<4000000,'full picking coverage and bounds storage')
    assert(picks.inside>=3 && picks.hits>30 && picks.hits<picks.probes,'interior, roof and ground probes')
    assert(picks.error<1e-6,'nearest full-resolution zoom point')
    assert(picks.fast>0 && picks.fast<picks.full*.05,'zoom triangle rejection')
    const beforeZoom = await view()
    const viewport = page.viewportSize()
    await page.mouse.move(viewport.width/2-96,viewport.height/2-53)
    await page.mouse.wheel(0,-110)
    await page.waitForFunction(range=>window.view().range<range,beforeZoom.range)
    const zoomed = await view()
    const scale = zoomed.range/beforeZoom.range
    assert(zoomed.p.every((v,i)=>Math.abs(v-(beforeZoom.p[i]*scale+picks.pivot[i]*(1-scale)))<1e-6),
      'off-axis wheel anchor inside C7 bounds')
    const occlusion = await page.evaluate(()=>window.renderOcclusion())
    console.log('Wall occlusion',JSON.stringify(occlusion))
    for(const {name,visible,full,changed} of occlusion){
      assert(visible.triangles>0 && visible.triangles<full.triangles*.9,name+' occluded triangles')
      assert(changed<16 && visible.calls<=full.calls+20,name+' occlusion framebuffer and draw calls')
      assert(visible.shadow>0 && visible.shadow===full.shadow,name+' independent sunlight')
    }
    const ground = await page.evaluate(()=>window.renderGround())
    for(const {visible,full,changed} of ground.results){
      const info = JSON.stringify({visible,full,changed})
      assert(full.faces===ground.total && full.faces>2500000, 'complete ground ' + info)
      assert(visible.faces>0 && visible.faces<full.faces*.45, 'ground visibility ' + info)
      assert(visible.shadow>0 && visible.shadow<full.shadow*.35, 'ground shadows ' + info)
      assert(visible.calls<=48 && changed<32, 'ground ranges and framebuffer ' + info)
    }
    console.log('Ground culling',JSON.stringify(ground.results))
    const plants = await page.evaluate(()=>window.renderFoliage())
    const details = JSON.stringify(plants)
    assert(plants.batches>0 && plants.batches<=32, 'foliage batches ' + details)
    assert(plants.count>0 && plants.count<plants.total*.6, 'plant visibility ' + details)
    assert.equal(plants.changed,0,'stationary matrix updates ' + details)
    assert(plants.returned<32 && plants.full<32, 'foliage framebuffer ' + details)
    assert(plants.lost>500, 'off-camera tree shadows ' + details)
    console.log('C7 foliage',details)
    const northWall = await page.evaluate(()=>window.lectureSection())
    console.log('Lecture north wall errors',northWall)
    assert(northWall.length===6 && northWall.every(e=>e<.0001),'ground and upper lecture walls')
    const entry = await page.evaluate(()=>window.renderLectureEntry())
    console.log('Lecture entrance',JSON.stringify(entry))
    assert(entry.lights.length===16 && entry.lights.every(d=>d>42),'lecture hall soffit lights')
    assert(entry.treads===21 && entry.error<.0001,'lecture stair zoom anchors')
    assert(entry.clearance[0]>=1.649 && entry.clearance[1]<1.74,'lecture stair and landing camera')
    const hall = await page.evaluate(()=>window.renderLectureHall())
    console.log('Lecture hall',JSON.stringify(hall))
    assert(hall.vertical>30 && hall.horizontal>30,'lecture hall slots')
    assert(hall.wall>30 && hall.glass.every(c=>c< -12),'lecture hall folded glazing and east screen')
    const plaza = await page.evaluate(()=>window.renderPlaza())
    assert.equal(plaza.length,9)
    for(const {top,rim,seats} of plaza){
      assert(top[2]>95 && top[2]-rim[2]>18 && rim[0]-rim[2]>15, 'C7 inlay ' + [top,rim])
      assert(seats.every(([r,g,b])=>r-b>18 && r>1.25*g && b<85), 'C7 bench boards ' + seats)
    }
    const tables = await page.evaluate(()=>window.renderTables())
    assert(tables.tops.length===24 && tables.tops.every(d=>d>35), 'C10 tabletops ' + tables.tops)
    assert(tables.pads.every(d=>d>30), 'C10 playing bays ' + tables.pads)
    assert(tables.bindings.length===6 && tables.bindings.every(d=>d>22), 'C10 bindings ' + tables.bindings)
    assert(tables.strands>100 && tables.gaps>150, 'C10 net weave ' + JSON.stringify(tables))
    const dorm = await page.evaluate(()=>window.renderDormCourts())
    assert(dorm.fields.length===160 && dorm.fields.every(d=>d>30), 'C9/C11 surfaces ' + dorm.fields)
    assert(dorm.gaps.every(d=>d>25), 'C9/C11 margins ' + dorm.gaps)
    assert(dorm.tapes.every(d=>d>15), 'C9/C11 net tapes ' + dorm.tapes)
    assert(dorm.wire, 'C9/C11 wire rendering')
    const courts = await page.evaluate(()=>window.renderDormCourts(true))
    assert(courts.fields.length===304 && courts.fields.every(d=>d>30), 'C7–C9 surfaces ' + courts.fields)
    assert(courts.gaps.length===16 && courts.gaps.every(d=>d>25), 'C7–C9 margins ' + courts.gaps)
    assert(courts.tapes.length===19 && courts.tapes.every(d=>d>15), 'C7–C9 net tapes ' + courts.tapes)
    assert(courts.wire, 'C7–C9 wire rendering')
    const west = await page.evaluate(()=>window.renderWestCourts())
    assert(west.courts.every(d=>d>40), 'West Gate 3 badminton courts ' + west.courts)
    assert(west.ends.every(d=>d>28), 'West Gate 3 surrounds ' + west.ends)
    assert(west.tapes.every(d=>d>25), 'West Gate 3 net bindings ' + west.tapes)
    assert(west.wire, 'West Gate 3 wire rendering')
    const volleyball = await page.evaluate(()=>window.renderVolleyball())
    assert(volleyball.fields.every(d=>d>25), 'volleyball playing areas ' + volleyball.fields)
    assert(volleyball.ends.every(d=>d< -30), 'volleyball runout ' + volleyball.ends)
    assert(volleyball.gaps.every(d=>d>15), 'volleyball gates ' + volleyball.gaps)
    assert(volleyball.wire, 'volleyball wire rendering')
    const hotel = await page.evaluate(()=>window.renderHotel())
    assert(hotel.cyan>60 && hotel.green>115, 'hotel water ' + JSON.stringify(hotel))
    assert(hotel.courts.every(([court,edge])=>court>35 && edge>15), 'hotel tennis ' + JSON.stringify(hotel))
    const contrast = await page.evaluate(()=>window.renderPool())
    assert(contrast.every(delta=>delta>20), 'pool lane contrast ' + contrast)
    const panes = await page.evaluate(()=>window.renderGym())
    assert(panes.every(count=>count>=12), 'visible skylight pixels ' + panes)
    const silver = await page.evaluate(()=>window.renderGarden())
    assert(silver.every(delta=>delta>45), 'sculpture contrast ' + silver)
    const panesAtAnnex = await page.evaluate(()=>window.renderAnnex())
    assert(panesAtAnnex.every(delta=>delta>18), 'annex roof glazing ' + panesAtAnnex)
    const terrace = await page.evaluate(()=>window.renderTerrace())
    assert(Math.abs(terrace.clearance-1.65)<.001, 'terrace camera ' + terrace.clearance)
    assert(terrace.contrast.every(delta=>delta>40), 'terrace canopy ' + terrace.contrast)
    const roof = await page.evaluate(()=>window.southCanopy())
    assert(roof.every(delta=>delta>30), 'south canopy blue contrast ' + roof)
    const bridge = await page.evaluate(()=>window.bridgeAnchors())
    assert(Math.abs(bridge.span[0]-bridge.base-6.08)<.002, 'north deck ' + JSON.stringify(bridge))
    assert(bridge.ramp[1]>2.2 && bridge.ramp[0]<bridge.span[0], 'ramp anchor ' + bridge.ramp)
    for(const station of [bridge.crest,bridge.south,bridge.west]){
      assert(Math.abs(station[0]-bridge.d4-6.1)<.002, 'south deck ' + JSON.stringify(bridge))
    }
    assert(Math.abs(bridge.below)<.001, 'underpass ' + bridge.below)
    assert.deepEqual(errors, [])
    console.log('Map OK: native mouse orbit, right/Shift pan, touch orbit, two-finger pan/zoom/twist, cancel, wheel, court rendering, twin floodlights, 4 tennis shelter passages, 4 residential basketball courts, 3 aisles and hoop, 12 south courts and 24 keys, foliage culling and off-camera shadows, 9 C7 tables and 18 benches, 6 C10 tables and net weave, 10 C9/C11 courts and nets, 19 C7–C9 courts and nets, 6 West Gate 3 courts and nets, 3 C6 volleyball courts and 5 entrances, lane-free hotel pool and both hotel courts, 10 pool lanes, 4 gym skylights, sculpture crescent and sail, annex roof glazing, terrace camera, 6 shelter bays, south canopy at 6 points, both bridge decks, ramp and underpass zoom anchors')
  } finally {
    server.close()
    await browser.close()
  }
})().catch(err => {console.error(err); process.exitCode = 1})
