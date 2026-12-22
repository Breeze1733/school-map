import * as T from 'three'
const $=s=>document.querySelector(s), V=(...a)=>new T.Vector3(...a)
const {sin,cos,PI,atan2,asin,hypot,min,max,abs}=Math, deg=PI/180,clamp=T.MathUtils.clamp
const up=V(0,0,1),right=V(),forward=V(),vertical=V(),mat=new T.Matrix4()
const cam=new T.PerspectiveCamera(58,1,.18,48000),pos=cam.position
const scene=new T.Scene(), textures={}, grounds=[], places=[], stands=[], foliage=[], closeups=[]
let terrain,field,renderer,canvas,sun,info,miniMap,mapped=true,selected,focusFlight,dirty=true
let yaw=0,pitch=0,roll=0,walking=false,stick=[0,0],timer,previous=0,miniSpan=0
const held=new Set(),pointers=new Map(),plane=new T.Plane(up,0)
const bin=window.DATA||{}
function invalidate(){dirty=true}
function message(s,duration=2700){
 clearTimeout(timer);$('#tip').textContent=s;$('#tip').hidden=false
 timer=setTimeout(()=>$('#tip').hidden=true,duration)
}
async function binary(file){
 const str=bin[file]
 if(!str)return await (await fetch(file)).blob()
 const data=Uint8Array.fromBase64?Uint8Array.fromBase64(str):Uint8Array.from(atob(str),ch=>ch.charCodeAt(0))
 delete bin[file];return new Blob([data])
}
async function loadTexture(key){
 const blob=await binary(key+'.webp'),src=URL.createObjectURL(blob)
 const texture=await new T.TextureLoader().loadAsync(src)
 texture.onUpdate=()=>{URL.revokeObjectURL(src);texture.onUpdate=null}
 texture.anisotropy=4;texture.colorSpace=T.SRGBColorSpace
 textures[key]=texture
 if(key==='land'){
  miniMap=document.createElement('canvas');miniMap.width=miniMap.height=3072
  miniMap.getContext('2d').drawImage(texture.image,0,0,3072,3072)
 }
 $('progress').value++
}
function setup(){
 renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance',alpha:false})
 renderer.shadowMap.enabled=true
 renderer.shadowMap.type=T.PCFShadowMap
 renderer.shadowMap.autoUpdate=false
 canvas=renderer.domElement;canvas.id='world';document.body.prepend(canvas)
 const resize=()=>{
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.65));renderer.setSize(innerWidth,innerHeight)
  cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();invalidate()
 }
 resize();addEventListener('resize',resize)
 scene.fog=new T.FogExp2(0xc6dce8,.00032)
 const hemi=new T.HemisphereLight(0xe4f1ff,0xd7b894,1.78);hemi.position.copy(up);scene.add(hemi)
 sun=new T.DirectionalLight(0xfff1d9,2.27);sun.castShadow=true
 sun.shadow.mapSize.setScalar(min(renderer.capabilities.maxTextureSize,innerWidth<700?2048:4096))
 sun.shadow.bias=-.000018;sun.shadow.normalBias=.055
 scene.add(sun,sun.target)
 const sky=new T.Mesh(new T.SphereGeometry(36500,36,18),new T.ShaderMaterial({
  side:T.BackSide,depthWrite:false,
  vertexShader:`varying vec3 direction;
   void main(){direction=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`varying vec3 direction;
   void main(){
    vec3 d=normalize(direction);
    float h=pow(max(d.z,0.),.53);
    vec3 col=mix(vec3(.64,.76,.827),vec3(.089,.34,.64),h);
    float sp=max(0.,dot(d,normalize(vec3(.76,-.55,.86))));
    col+=vec3(1.,.83,.58)*(.18*pow(sp,12.)+.27*pow(sp,110.)+smoothstep(.9998,.99995,sp));
    gl_FragColor=vec4(col,1.);
    #include <colorspace_fragment>
   }`
 }))
 sky.renderOrder=-50;sky.frustumCulled=false;scene.add(sky);scene.userData.sky=sky
}
async function groundMap(){
 const bitmap=await createImageBitmap(await binary('ground.png'))
 const c=document.createElement('canvas');c.width=c.height=3600
 const ctx=c.getContext('2d')
 ctx.drawImage(bitmap,0,0);bitmap.close()
 field=ctx.getImageData(0,0,3600,3600).data
 // Upload only contact shade. A decoded blob image can be evicted between
 // revoking its URL and the first WebGL draw of this large scene.
 const shade=new Uint8Array(3600*3600)
 for(let i=0;i<shade.length;i++)shade[i]=field[4*i+2]
 terrain=new T.DataTexture(shade,3600,3600,T.RedFormat)
 terrain.flipY=true
 terrain.magFilter=T.LinearFilter;terrain.minFilter=T.LinearMipmapLinearFilter
 terrain.generateMipmaps=true;terrain.needsUpdate=true
}
function facades(){
 function lettering(text,x,y,z,angle,w,h,color,vertical=false){
  const c=document.createElement('canvas')
  c.width=vertical?170:text==="B11"?304:text.length===1?145:text.length===2?224:1024;c.height=vertical?590:165
  const ctx=c.getContext('2d');ctx.fillStyle=color;ctx.textAlign='center';ctx.textBaseline='middle'
  ctx.font='bold '+(vertical?Math.min(135,Math.floor(547/text.length)):130)+'px Microsoft YaHei'
  if(vertical==='rotate'){
   ctx.translate(c.width/2,c.height/2);ctx.rotate(PI/2);ctx.font='bold 45px Arial';ctx.fillText(text,0,0,c.height-9)
  }else if(vertical)Array.from(text).forEach((s,i)=>ctx.fillText(s,85,(i+.5)*590/text.length))
  else ctx.fillText(text,c.width/2,c.height/2,c.width-12)
  const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4
  const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:tex,alphaTest:.28,transparent:true}))
  m.rotation.order='ZXY';m.rotation.z=angle+PI/2;m.rotation.x=PI/2
  m.position.set(x,y,z+siteLevel(x,y));scene.add(m)
 }
 lettering('西亚兴安',-414.47,254.52,7.29,0,1.59,5.12,'#f3e9dd',true)
 lettering('西亚兴安超市',-412.75,265.93,4.14,0,7.43,0.98,'#fff1db')
 lettering('书韵香咖啡店',272.86,550.9,6.85,-PI/2-.32,5.5,.61,'#474439')
 const axis=Math.atan2(-170,278)
 lettering('国际教育学院',343*cos(axis)-130.16*sin(axis),343*sin(axis)+130.16*cos(axis),13.73,PI+axis,1.28,11.62,'#23423d',true)
 lettering('B9',111.94,177.35,11.85,PI,2.62,1.48,'#344b52')
 lettering('法学院',111.93,177,3.52,PI,4.4,.91,'#ecd9ac')
 lettering('知识产权学院',111.93,177,2.65,PI,4.91,.59,'#ecd9ac')
 lettering('法',87.395,182,1.39,PI,1.12,1.21,'#992a24')
 lettering('启悟未来',296.72,-73,1.15,0,2.48,.67,'#a55147')
 const stopA=4.36526
 for(const u of [-3.54,3.54]){
  const x=-305.382+u*cos(stopA)-.645*sin(stopA),y=62.198+u*sin(stopA)+.645*cos(stopA)
  lettering('华  工',x,y,1.657,stopA-PI/2,1.56,.507,'#215047')
  lettering('HUA GONG',x,y,1.317,stopA-PI/2,1.019,.182,'#31574c')
 }
 lettering('B11',230.95,411.052,10.41,-PI/2,2.84,1.225,'#293f46')
 lettering('A4',30.78,411.577,7.36,-PI/2,1.39,1.02,'#35393d')
 lettering('A4',31.15,454.263,7.36,PI/2,1.39,1.02,'#35393d')
 lettering('A5',71.57,430.614,7.65,-PI/2,1.18,.91,'#35393d')
 const b=183*deg
 for(let i=0;i<3;i++)lettering('A'+(i+1),-19.81,167.54+i*88+24.3,5.98,0,1.66,1.04,'#283032')

 lettering('华南理工大学“一站式”学生社区 — 知行空间',158.4,747.62,7.63,-PI/2,17.86,1.02,'#fff3df')
 lettering('大学城中心酒店',53,789.665,31.55,PI/2,23,1.83,'#a42a1f')
 lettering('E1',147.13,756.53,40.26,PI,2.69,1.95,'#f1f2ef')
 lettering('C8',-522.28,376.41,6.31,PI/2,1.84,1.16,'#31393f')
 lettering('The First Dining Hall',-344.51,229.425,6.71,-2.0136,1.36,4.83,'#242f31','rotate')
 lettering('第一学生饭堂',-343.52,228.96,6.72,-2.0136,1.02,5.53,'#263337',true)
 lettering('第二学生饭堂',-303.94,566.85,11.83,-2.005,.98,5.95,'#faf5e4',true)
 lettering('遇 见 小 面',-387.45,525.4,7.65,0,6.45,1.54,'#fff4e4')
 lettering('小',-387.17,520.77,7.66,0,1.54,1.58,'#a63740')
 for(const [label,offset,width] of [['麦当劳',-5.55,3.1],['luckin coffee',0,4.45],['BAOYE',5.55,3.01],['CHUCHAT',11.1,4.1]]){
  lettering(label,offset<0?-387.028:-387.36,532.7+offset,offset<0?3.226:3.0,0,width,.55,'#fff6e7')
 }
 lettering('校医院   Medical Center',-246.41,670.08,9.3,-2.006,16.24,1.09,'#fff1d0')
 lettering('圖書館',65.88*cos(b),65.88*sin(b),25.95,b+PI,2.81,9,'#ffd694',true)
 lettering('学术大讲堂',82.18,49.593,14.19,-PI/2,1.14,5.83,'#f2e6ce',true)
 for(const [i,letter] of Array.from('音樂廳').entries()){
  const t=(221+i*10)*deg,x=25.18*cos(t),y=17.18*sin(t),a=27*deg
  lettering(letter,-120+x*cos(a)-y*sin(a),-6+x*sin(a)+y*cos(a),11.86,a+atan2(25*sin(t),17*cos(t)),1.24,1.35,'#f4ebda')
 }
}
// Mesh heights and the navigation raster are relative to the same site datum.
let grade
function initLevels(data){
 const bytes=atob(data.cm),z=new Float32Array(data.nx*data.ny)
 for(let i=0;i<z.length;i++)z[i]=(bytes.charCodeAt(i*2)+256*bytes.charCodeAt(i*2+1))*.01
 grade={...data,cm:null,z}
}
function siteLevel(x,y){
 const {x0,y0,step,nx,ny,z}=grade
 const u=(x-x0)/step,v=(y-y0)/step
 if(u<0||v<0||u>=nx-1||v>=ny-1)return 0
 const i=u|0,j=v|0,k=i+j*nx,a=u-i,b=v-j
 return (1-b)*((1-a)*z[k]+a*z[k+1])+b*((1-a)*z[k+nx]+a*z[k+nx+1])
}
function lakeLevel(){
 let near=Infinity,h=0
 for(const [x,y,z] of grade.lakes){
  const d=(x-pos.x)**2+(y-pos.y)**2
  if(d<near){near=d;h=z}
 }
 return h
}
function altitude(){return pos.z-siteLevel(pos.x,pos.y)}
function addGround(){
 for(const [id,width,z] of [['horizon',73500,-.83],['land',info.span,-.29]]){
  // Subdivide the regional planes so clipping a 73.5 km triangle near the
  // camera cannot put it above a bridge or lake in the depth buffer.
  const n=id==='land'?512:128
  const g=new T.PlaneGeometry(width,width,n,n)
  if(id==='land'){
   // Concentrate vertices around the campus while preserving regional UVs.
   const {position,uv}=g.attributes
   const axis=t=>Math.sign(t)*(abs(t)<=192?abs(t)*6:1152+(abs(t)-192)*(width/2-1152)/64)
   for(let i=0;i<position.count;i++){
    const x=axis(i%(n+1)-n/2),y=axis(n/2-Math.floor(i/(n+1)))
    position.setXYZ(i,x,y,siteLevel(x,y))
    uv.setXY(i,x/width+.5,y/width+.5)
   }
  }
  const ground=new T.Mesh(g,new T.MeshLambertMaterial({map:textures[id]}))
  ground.position.z=z;ground.receiveShadow=true;scene.add(ground);grounds.push(ground)
 }
}
function surfaces(city){
 const material=new T.MeshLambertMaterial({flatShading:true,vertexColors:true,side:T.DoubleSide})
 material.shadowSide=T.DoubleSide
 material.customProgramCacheKey=()=>city?'regional-v2':'campus-v7'
 material.onBeforeCompile=shader=>{
  shader.uniforms.uBase={value:terrain}
  shader.vertexShader='varying vec3 vSite; varying float vWall;attribute float kind;attribute float localZ;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvSite=vec3(position.xy,localZ);vWall=kind;')
  const extra=city?`
   if(abs(normalWorld.z)<.3){
    float u=(vSite.x*.94+vSite.y*.79)/3.51;
    float b=fract(vSite.z/3.42);
    float k=step(.24,b)*step(b,.86)*step(.23,fract(u));
    float distFade=1.-smoothstep(700.,2100.,length(vViewPosition));
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.16,.25,.29),k*.72*distFade);
    diffuseColor.rgb*=.81+.19*smoothstep(.2,6.,vSite.z);
   }`:`
   vec2 gridUV=(vSite.xy-vec2(0.,135.))/1800.+.5;
   if(vSite.z<2.4&&min(gridUV.x,gridUV.y)>0.&&max(gridUV.x,gridUV.y)<1.)
    diffuseColor.rgb*=mix(texture2D(uBase,gridUV).r,1.,smoothstep(.2,2.4,vSite.z));
   float rangeM=length(vViewPosition);
   vec2 tang=normalize(vec2(-normalWorld.y,normalWorld.x)+vec2(.0001,.0002));
   float along=dot(tang,vSite.xy);
   if(rangeM<88.&&vSite.z>.18&&abs(normalWorld.z)<.28){
    float shade=clamp(.69+.33*smoothstep(.1,3.4,vSite.z),.64,1.);
    diffuseColor.rgb*=mix(shade,1.,smoothstep(45.,88.,rangeM));
   }
   if(vWall>11.5&&vWall<12.5){
     diffuseColor.rgb=vec3(.92,.89,.79);
     totalEmissiveRadiance+=vec3(.76,.69,.56);
   }else if(vWall>10.5&&vWall<11.5){
     // Fine chain-link viewed on the plane of each fence bay, including the curved ends.
     vec2 q=vec2(along+vSite.z,along-vSite.z)*7.8;
     // Limit coverage in each direction. At a shallow angle a pixel
     // can span several diamonds and must not become a solid wall.
     vec2 fw=max(fwidth(q),vec2(.0001));
     vec2 wire=min(vec2(.032)+fw*.16,vec2(.085))*(1.-smoothstep(.28,.86,fw));
     if(rangeM>56.||all(greaterThanEqual(abs(fract(q)-.5),wire)))discard;
   }else if(vWall>9.5&&vWall<10.5){
     vec2 uv=vSite.xy;
     float n=fract(sin(dot(floor((uv+vec2(.66,-.41)*vSite.z)*76.),vec2(12.81,74.7)))*8732.);
     uv+=vec2(vSite.z*.86,-vSite.z*.63);
     float bed=sin(uv.x*3.2+sin(uv.y*2.6))*cos(uv.y*4.4);
     diffuseColor.rgb*=.97+.11*bed+.62*(n-.5)*(1.-smoothstep(7.,42.,rangeM));
   }else if(vWall>8.5 && abs(normalWorld.z)>.75){
     vec2 uv=vSite.xy;
     if(vWall>12.5){
       // Chainage and lateral offset, using the fitted south arc or north approach.
       if(uv.y<300.){
         vec2 radial=uv-vec2(32.851,759.633);
         uv=vec2(691.367*atan(-radial.x,-radial.y),length(radial)-691.367);
       }else{
         vec2 d=uv-vec2(-166.5,504.5);
         float s=dot(d,vec2(-.94095,.33854));
         uv=vec2(s,dot(d,vec2(.33854,.94095))+10.8-7.6*smoothstep(0.,50.2,34.-s));
       }
     }else if(uv.y<98.)uv=mat2(.853,.522,-.522,.853)*uv;
     uv/=vec2(.82,.56);
     vec2 ds=abs(fract(uv+.5)-.5);
     vec2 fw=max(fwidth(uv),vec2(.0001));
     vec2 edge=1.-smoothstep(vec2(.004),.012+fw,ds);
     float p=fract(sin(dot(floor(uv),vec2(23.7,62.42)))*8935.);
     float joint=max(edge.x,edge.y);
     diffuseColor.rgb*=1.+(.116*(p-.5)-.28*joint)*(1.-smoothstep(.047,.24,max(fw.x,fw.y)));
   }else if(vWall>7.5 && vWall<8.5){
     vec2 q=vSite.xy;
     float aggregate=fract(sin(dot(floor(q*103.),vec2(12.23,38.73)))*1231.);
     float repair=sin(q.x*.49+sin(q.y*.96))*cos(q.y*.68+sin(q.x*1.81));
     diffuseColor.rgb*=.96+.105*repair+.046*sin(q.x*7.4+q.y*3.3)+.54*(aggregate-.5)*(1.-smoothstep(4.,19.,rangeM));
   }else if(vWall>6.5&&vWall<7.5){
     vec2 q=vSite.xy;
     float rough=fract(sin(dot(floor(q*47.),vec2(10.31,26.27)))*495.);
     float grain=sin(q.x*2.1+sin(q.y*1.3))*sin(q.y*3.95+sin(q.x*.61));
     diffuseColor.rgb*=1.+.07*grain+.057*sin(q.x*.35+q.y*.12)+.44*(rough-.5)*(1.-smoothstep(12.,86.,length(vViewPosition)));
    }else if(vWall>5.5&&vWall<6.5&&abs(normalWorld.z)<.5){
     vec2 tiles=vec2(along,vSite.z)*vec2(4.12,12.4);
     vec2 fw=max(fwidth(tiles),vec2(.001));
     tiles.x+=.5*mod(floor(tiles.y),2.);
     vec2 edge=abs(fract(tiles)-.5);
     vec2 joint=smoothstep(vec2(.481,.451)-fw*.5,vec2(.481,.451)+fw*.5,edge);
     float seam=max(joint.x,joint.y);
     float mottling=fract(sin(dot(floor(tiles),vec2(15.37,43.15)))*371.);
     float speck=fract(sin(dot(floor(tiles*vec2(34.,11.)),vec2(58.11,4.43)))*9873.);
     float macro=sin(along*.72+sin(vSite.z*.77))*.025+cos(along*2.66)*.014;
     diffuseColor.rgb*=1.+macro+((mottling-.5)*.256-.31*seam)*(1.-smoothstep(.4,1.7,fw.y))+.19*(speck-.5)*(1.-smoothstep(.04,.31,fw.y));
     diffuseColor.rgb+=vec3(.046,.04,.035)*joint.y*(1.-smoothstep(.19,.62,fw.y));
    }else if(vWall>4.5&&vWall<5.5){
     vec2 meshUV=vec2((vSite.x-vSite.y*.17)*11.5,vSite.z*5.);
     // Fade each direction separately at grazing angles. Subpixel wires
     // otherwise fill the whole bay with opaque fragments.
     vec2 fw=max(fwidth(meshUV),vec2(.001));
     vec2 width=min(vec2(.042)+fw*.23,vec2(.115))*(1.-smoothstep(.24,.64,fw));
     vec2 d=abs(fract(meshUV+.5)-.5);
     if(all(greaterThanEqual(d,width))||rangeM>36.)discard;
    }else if(vWall>3.5&&vWall<4.5){
     vec3 q=vSite*vec3(1.,1.,1.8);
     float grain=fract(sin(dot(floor(q*91.),vec3(3.71,9.17,1.58)))*9137.);
     float veins=sin(3.6*q.x+6.1*q.z+1.5*sin(q.z+7.*q.y)+1.75*sin(q.x*3.2+q.z));
     diffuseColor.rgb*=.98+.085*veins+.04*sin(q.y*27.+sin(q.z*12.))+.52*(grain-.5)*(1.-smoothstep(8.,45.,length(vViewPosition)));
     diffuseColor.rgb*=.66+.34*smoothstep(.75,1.6,vSite.z);
    }else if(vWall>2.5&&vWall<3.5){
    float f=sin(vSite.x*1.9-vSite.y*4.1+sin(vSite.x*.82+vSite.y*1.56)*2.4);
    float g=sin(vSite.x*4.7+vSite.y*4.9+sin(vSite.y)*1.7);
    if(vSite.z<0.){
     vec3 water=mix(vec3(.042,.112,.085),vec3(.083,.115,.051),smoothstep(382.,496.,vSite.y));
     float grazing=pow(1.-abs(dot(normalize(vViewPosition),normal)),2.);
     diffuseColor.rgb=mix(water,vec3(.19,.28,.33),grazing*.84);
    }
    diffuseColor.rgb*=.98+(.07*f+.042*g)*(1.-smoothstep(80.,440.,length(vViewPosition)));
    diffuseColor.rgb+=vec3(.02,.068,.093)*pow(1.-abs(dot(normalize(vViewPosition),normal)),3.);
   }else if(vWall>1.5&&vWall<2.5){
    vec3 refl=reflect(-normalize(vViewPosition),normal);
    float skyH=(vec4(refl,0.)*viewMatrix).z;
    float panel=fract(sin(dot(floor(vec2((vSite.x+vSite.y)*.3,vSite.z*.264)),vec2(14.93,33.71)))*9721.);
    vec3 ray=(vec4(refl,0.)*viewMatrix).xyz;
    float u=dot(ray.xy,tang)*28.+along*.31;
    float ridge=.073+.062*sin(u*.72)+.035*cos(u*1.37)+.019*sin(u*3.4)-.012*vSite.z;
    float horizon=smoothstep(ridge-.035,ridge+.035,skyH);
    float edge=abs(fract(along*.81)-.5);
    float wallShade=1.-smoothstep(.38,.49,edge);
    diffuseColor.rgb*=.89+.11*wallShade;
    float blinds=1.-smoothstep(.017,.055,abs(fract(vSite.z*8.)-.5));
    diffuseColor.rgb*=.68+.53*panel+.21*blinds*step(.73,panel)*(1.-smoothstep(13.,46.,rangeM));
    vec3 reflected=mix(vec3(.012,.033,.018),vec3(.178,.256,.303),horizon)*(.55+.43*panel);
    totalEmissiveRadiance+=reflected*mix(.48,1.,smoothstep(-.09,.31,skyH));
    diffuseColor.rgb*=.68;
    diffuseColor.rgb+=vec3(.075,.11,.128)*pow(1.-abs(dot(normalize(vViewPosition),normal)),3.);
   }else if(vWall>.5){
    float noise=fract(sin(dot(floor(vSite*24.),vec3(3.13,7.33,13.1)))*7913.);
    diffuseColor.rgb*=1.+.15*(noise-.5)*(1.-smoothstep(32.,230.,length(vViewPosition)));
    if(abs(normalWorld.z)<.45)diffuseColor.rgb*=.77+.23*smoothstep(.1,3.7,vSite.z);
    if(rangeM<33.&&vSite.y>759.&&vSite.x>149.&&vSite.x<406.&&vSite.y<826.&&diffuseColor.g>.42){
     float level=vSite.z/3.7;
     float spill=pow(fract(level+.08),2.)*(.51+.49*cos(along*1.82));
     totalEmissiveRadiance+=vec3(.14,.128,.107)*spill*(1.-smoothstep(14.,33.,rangeM));
    }
   }`
  shader.fragmentShader='uniform sampler2D uBase; varying vec3 vSite;varying float vWall;\n'+shader.fragmentShader.replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nvec3 normalWorld=(vec4(normal,0.)*viewMatrix).xyz;\n'+extra)
 }
 return material
}
let spring=true
const flowerState={value:1}
// A cutout cluster of bent twigs and elliptical leaves. Branch vertices use the opaque centre texel.
function leafMaterial(){
 const c=document.createElement('canvas');c.width=c.height=256
 const p=c.getContext('2d')
 let seed=653
 const random=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)
 const gray=t=>'rgb('+[t,t,t].join(',')+')'
 function twig(x,y,angle,len,level){
  const X=x+Math.cos(angle)*len,Y=y+Math.sin(angle)*len
  p.strokeStyle=gray(150);p.lineWidth=.79+level*.76;p.beginPath();p.moveTo(x,y);p.lineTo(X,Y);p.stroke()
  if(level>0){
   for(let i=0;i<6;i++){
    const t=.29+i*.137
    twig(x+(X-x)*t,y+(Y-y)*t,angle+(i%2?1:-1)*(.47+random()*.82),len*(.28+random()*.23),level-1)
   }
  }else{
   for(let j=0;j<8;j++){
    p.save()
    const t=j/8
    p.translate(x+(X-x)*t,y+(Y-y)*t)
    p.rotate(angle+(j%2?-1:1)*(.5+random()*.71))
    const w=6+random()*7,h=2.2+random()*3.6
    p.beginPath();p.moveTo(0,0);p.quadraticCurveTo(.45*w,-h,w,0);p.quadraticCurveTo(.62*w,h,0,0)
    p.fillStyle=gray(Math.round(142+random()*112));p.fill()
    p.restore()
   }
  }
 }
 for(let k=0;k<5;k++)twig(128,137,k*2.4,62+random()*27,2)
 p.fillStyle='#fff';p.fillRect(124,124,8,8)
 const map=new T.CanvasTexture(c);map.anisotropy=4
 const leaf=new T.MeshLambertMaterial({map,alphaTest:.37,vertexColors:true,side:T.DoubleSide})
 leaf.onBeforeCompile=s=>{
  s.uniforms.flowers=flowerState
  s.vertexShader='varying vec3 vBranch; varying float vBlade;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvBranch=position;vBlade=kind;')
  s.fragmentShader='varying vec3 vBranch; varying float vBlade;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   float detailFade=1.-smoothstep(8.,35.,length(vViewPosition));
   if(vBlade<.5){
    float angle=atan(vBranch.y,vBranch.x+.00001);
    float ridge=sin(angle*17.+sin(angle*3.1+vBranch.z*27.)+vBranch.z*9.);
    float fleck=fract(sin(dot(floor(vBranch*vec3(363.,384.,326.)),vec3(5.2,3.74,8.67)))*1239.);
    diffuseColor.rgb*=.98+(.21*ridge+.42*(fleck-.5)+.08*sin(37.*angle+vBranch.z*28.))*detailFade;
    diffuseColor.rgb*=.64+.36*smoothstep(0.,.16,vBranch.z);
   }else{
    float f=clamp(vBranch.z*.5,.28,1.);
    diffuseColor.rgb*=mix(.68,1.47,f);
    diffuseColor.rgb+=vec3(.013,.023,.002)*smoothstep(.9,1.8,vBranch.z);
   }`)
  s.vertexShader='attribute float kind;uniform float flowers;\n'+s.vertexShader.replace('#include <color_vertex>','#include <color_vertex>\nfloat treeTone=fract(sin(dot(instanceMatrix[3].xy,vec2(31.12,13.47)))*719.); if(kind>.5)vColor.rgb*=mix(vec3(.84,.91,.82),vec3(1.18,1.08,.92),treeTone);if(kind>1.5)vColor.rgb=mix(vec3(.086,.236,.052),vColor.rgb,flowers);')
  s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nif(abs(vMapUv.x-.5)+abs(vMapUv.y-.5)>.001)normal=normalize(normal*.68+mat3(viewMatrix)*vec3(0.,0.,.91));')
 }
 return leaf
}

async function loadMesh(file,city){
 const blob=await binary(file)
 const buf=await new Response(blob.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
 let off=4+new DataView(buf).getUint32(0,true)
 const meta=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,off-4)))
 if(!city)initLevels(meta.grade)
 const pal=meta.colors.map(c=>new T.Color('#'+c).toArray().map(n=>Math.round(255*n)))
 const types=meta.colors.map(c=>c==='fff1ce'?12:c==='304844'?11:['617a38','68834c','79654d','746348','88755b','527635','557a31','456334','577a31','537634','627e34','698937','78953b','829f3f','52713a','749546','839b4a','789339','64803f'].includes(c)?10:
  ['b38770','c8c5bc','c9c6bc','c3bdb0','bba999','a25f48','b4b6ad','bc9079','cdc6b5','d3c6af','c6c1b3','c5c3b9','c9c7c2','b3b2af','bdbcb7','a2a4a1','ceccc4','b9b9b4','d8d3c5','c4c0af','c7bda7','ccc8be','ddd7c9','8d9592','a2a49b','c7c2b7','c3beb3','ae9e8f','bdb6a7','bcb7ae','b7b3a8','c4bfb3'].includes(c)?9:
  ['565d61','646e73','737b7d','858881'].includes(c)?8:['789e50','7e9b51','719352','799646','92a85a','7ca760','7ea65a','699455','668743','597935','516633','67813a','668743'].includes(c)?7:['bb704a','935233','bb7855','945d48','b66e4c','ac644a','ae654a','ca8769','bd7853','ba724e','bd815f','b87a53','bf815a','a18278','b98e81','b28e80','9d7e75','b46949','b46a4b','b46b4a','b66847','a98277','a17b70','aa8475','b66847','bb704b','b56140','c27851','b8623d','cc7750','b76b4e','b86a44','a77b65','ad553c','b56b45','b56641','aa5339','b15735','be6744','b7603c','b97050','a76040','ae5337','b96341'].includes(c)?6:c==='7194ad'?5:['c6b59e','c4a885','ac8e69'].includes(c)?4:c==='318697'||c==='49b5d2'?3:['526c73','395665','326472','397582','395560','304655','426775','325865','273f48','396477','3e5769','395261','304957','344550','435764','365461','384d53','30464b','345969','3a5863','233d49','294659','274651','314c52','355562','37636a','2c6872','38565e'].includes(c)?2:1)
 const material=surfaces(city),leaves=city?null:leafMaterial()
 const dummy=new T.Object3D(),detail=new Map()
 for(const [name,n,f] of meta.mesh){
  const v=new Float32Array(buf,off,n*3),faces=new Uint32Array(buf,off+12*n,f*4)
  off+=n*12+16*f
  const g=new T.BufferGeometry()
  let posAttr,colors,kind
  if(city){
   posAttr=new Float32Array(f*9);colors=new Uint8Array(f*9);kind=new Uint8Array(f*3)
   for(let i=0;i<f;i++)for(let j=0;j<3;j++){
    const d=faces[4*i+j]*3,k=9*i+3*j
    posAttr.set(v.subarray(d,d+3),k);colors.set(pal[faces[4*i+3]],k)
   }
  }else{
   const index=new Uint32Array(f*3)
   colors=new Uint8Array(n*3);kind=new Uint8Array(n);posAttr=v.slice()
   for(let i=f-1;i>=0;i--){
    const c=faces[4*i+3],rgb=pal[c]
    for(let j=0;j<3;j++){
     const k=index[3*i+j]=faces[4*i+j];colors[3*k]=rgb[0];colors[3*k+1]=rgb[1];colors[3*k+2]=rgb[2]
     kind[k]=types[c]
    }
   }
   g.setIndex(new T.BufferAttribute(index,1))
  }
  const localZ=new Float32Array(posAttr.length/3),pad=grade.floors[name]
  const template=meta.instances[name]||name.startsWith('detail/')
  for(let i=0,k=0;i<localZ.length;i++,k+=3){
   const z=localZ[i]=posAttr[k+2]
   if(template)continue
   const base=siteLevel(posAttr[k],posAttr[k+1])
   // Upper walls and roofs stay level. Let the plinth meet the terrain.
   posAttr[k+2]+=pad===undefined?base:base+(pad-base)*clamp(z,0,1)
  }
  g.setAttribute('localZ',new T.BufferAttribute(localZ,1))
  const bridgeDeck=name==='deck/南天桥'||name==='deck/北天桥'
  if(bridgeDeck){
   for(let j=0;j<n;j++)if(kind[j]===9)kind[j]=13
  }
  g.setAttribute('position',new T.BufferAttribute(posAttr,3));g.setAttribute('color',new T.BufferAttribute(colors,3,true))
  if(meta.sprays?.[name]){
   const uv=new Float32Array(n*2).fill(.5)
   kind.fill(0)
   for(const code of meta.sprays[name]){
    const start=code>>1
    uv.set([0,0,1,0,1,1,0,1],start*2)
    kind.fill(1+(code&1),start,start+4)
   }
   g.setAttribute('uv',new T.BufferAttribute(uv,2))
  }
  g.setAttribute('kind',new T.BufferAttribute(kind,1));g.computeVertexNormals();g.computeBoundingSphere()
  if(name.startsWith('detail/')){detail.set(name.split('/')[1],g);continue}
  const rows=meta.instances[name]
  function put(obj){
   obj.name=name;obj.castShadow=!name.startsWith('net/')&&!name.startsWith('glazing/');obj.receiveShadow=true;scene.add(obj)
   if(bridgeDeck||walkSurfaces.has(name)){
    g.computeBoundingBox()
    floorMeshes.push(obj)
   }
   if(city||name.startsWith('block/'))stands.push(obj)
   if(name.startsWith('fine/'))closeups.push(obj)
  }
  if(name.startsWith('glazing/')){
   put(new T.Mesh(g,new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide,transparent:true,opacity:.43,depthWrite:false})))
  }else if(!rows)put(new T.Mesh(g,material))
  else{
   // Spatially batch the crowns, so a street-level camera draws only the visible blocks.
   const high=new T.InstancedMesh(detail.get(name.split('/')[1]),leaves,rows.length)
   high.frustumCulled=false;high.count=0;put(high)
   const groups=new Map()
   for(const [x,y,z,a,s,h] of rows){
    const key=Math.floor(x/160)+'/'+Math.floor(y/160)
    if(!groups.has(key))groups.set(key,[])
    dummy.position.set(x,y,z+siteLevel(x,y));dummy.rotation.z=a;dummy.scale.set(s,s,h);dummy.updateMatrix()
    groups.get(key).push(dummy.matrix.clone())
   }
   for(const ms of groups.values()){
    const o=new T.InstancedMesh(g,leaves,ms.length);ms.forEach((m,i)=>o.setMatrixAt(i,m))
    o.computeBoundingSphere();put(o);foliage.push({o,high,ms})
   }
  }
 }
 if(!city)makePlaces(meta.tags)
 $('progress').value++
}
function makePlaces(tags){
 const add=(name,x,y,z,kind,rank,alias='')=>places.push({name,p:V(x,y,z+siteLevel(x,y)),kind,rank,alias})
 const services={
  '南天桥体育馆口':'南桥东口 体育馆桥头 南天桥东侧','南天桥生活区口':'南桥西口 一饭桥头 南天桥西侧 南天桥推车坡 南桥推车坡',
  '北天桥网球场口':'北桥东口 网球场桥头 北天桥东侧','北天桥二饭口':'北桥西口 二饭桥头 北天桥西侧 北桥推车坡 北天桥推车坡 北天桥推车槽',
  '北天桥梯道':'北天桥台阶 北桥梯道 北天桥楼梯 北桥楼梯 北桥台阶 篮球场梯道','二饭门前广场':'二饭广场 二饭入口 二饭连接处 第二饭堂门前','北天桥桥面':'北桥桥面 北桥顶棚 北桥雨棚',
  '南天桥桥下':'南桥桥下 中环东路南段','北天桥桥下':'北桥桥下 中环东路北段',
  'A4 北阶':'教学主楼北门 北台阶 A4北门','A4 南门平台':'教学主楼南门 南广场 A4正门','A4 西翼':'教学主楼弧形西翼 A4西侧',
  'A4 与 A5 连廊':'A4A5连廊 教学楼连廊','韵湖弧岸':'韵湖北岸 韵湖转角','A4 内庭':'教学主楼天井 A4中庭',
  '韵湖折桥':'韵湖曲桥 韵湖景观桥 A2 折桥','韵湖西岸台阶':'韵湖亲水平台 韵湖台阶','图书馆正门':'大学城图书馆入口 图书馆门厅',
  '图书馆采光顶':'图书馆天窗 图书馆屋顶','图书馆西立面':'图书馆背面','音乐厅南阶':'音樂廳 音乐厅台阶','文雍广场旗台':'升旗台 旗杆',
  'B9':'法学院 知识产权学院 新闻与传播学院','B11':'艺术学院 设计学院','B4':'环境与能源学院',
  'B3 内庭':'计算机学院 庭院','启悟未来石':'计算机学院题字石 B3 树丛','B11 露天剧场':'露天舞台 艺术学院 圆形剧场','国际教育学院门厅':'B1 前门',
  'D4 教师宿舍':'物业服务中心 物业办公室','C1 宿舍':'打印店','C10 宿舍':'快递取件点 打印店',
  'C11 宿舍':'尚学空间 一站式学生社区','第二饭堂':'顺丰快递服务中心',
  '图书馆':'圖書館 木棉空间 打印机 咖啡厅','书韵香咖啡店':'仁厚里 咖啡厅 cafe',
  '南区田径场':'教学区体育场 教学区运动场 足球场 跑道','生活区田径场':'生活区体育场 运动场 足球场 跑道',
  '中心酒店泳池':'酒店游泳池','游泳场':'游泳池 游泳馆','西亚兴安超市':'一饭对面 学生服务中心'
 }
 const prominent=['图书馆','教学主楼','A4 教学主楼','体育馆','南门','中心广场','韵湖','南区田径场','学术大讲堂','生活区田径场','第一饭堂']
 for(const [name,[x,y,h]] of Object.entries(tags)){
  const code=name.split(' ')[0]
  const extra=info.campus.find(a=>a[0].match(/^[ABCD]\d+/)?.[0]===code)?.[0]||''
  const important=prominent.includes(name)
  add(name,x,y,h+2.3,name.endsWith('湖')?'water':important?'major':'poi',important?2:3,extra+' '+(services[name]||'')+(name==='图书馆'?' T3 library':name==='南门'?' 正门 gate 校名石 校训石 南门广场':name==='南天桥'?' 南区天桥 南区人行天桥 南桥 一饭天桥':name==='北天桥'?' 北区天桥 北区人行天桥 北桥 二饭天桥':name==='第一饭堂'?' 一饭 第一食堂':name==='第二饭堂'?' 二饭 第二食堂':name.startsWith('E')?' E区 研究生公寓 知行空间 一站式学生社区 E区快递服务中心':name==='中心广场'?' 文雍广场':name==='医保中心'?' 校医院 门诊部':name==='B12'?' 基础实验楼 实验楼':name==='生活区商铺'?' 二饭对面':name==='C10 林荫路'?' C17 校道 林荫大道':name==='学术大讲堂'?' T1 礼堂':''))
 }
 add('华南理工大学 · 大学城校区',-30,104,55,'major',0,'华工 SCUT')
 add('生活区环路 · 一饭段',-376.4,219.5,1.9,'road',5,'校道 坡度 下坡 一饭到二饭')
 add('教学区环路 · 东段',230.6,94.3,1.9,'road',5,'校道 坡度 上坡')
 add('教学区环路 · 体育馆段',-108.3,159.2,1.9,'road',5,'校道 坡度 体育馆东侧')
 add('广州大学城',-1550,690,25,'district',0,'小谷围')
 const seen=new Set()
 for(const [n,x,y,c,type] of info.places){
  const name=c==='railway'&&!n.endsWith('站')?n+'站':n
  if(!name||name.length>29||/^[0-9]/.test(name))continue
  const id=name+Math.round(x/190)+','+Math.round(y/190)
  if(seen.has(id))continue
  seen.add(id)
  add(name,x,y,5,c==='railway'?'metro':type==='road'?'road':type==='place'?'district':'poi',c==='railway'?1:type==='road'?5:type==='place'?4:6,c==='bus'?'公交站':c==='railway'?'地铁站':'')
 }
 places.sort((a,b)=>a.rank-b.rank)
}

// A moving eye with no orbit radius, target or fixed roll.
function orient(){
 forward.set(sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),sin(pitch))
 right.set(cos(yaw),-sin(yaw),0).applyAxisAngle(forward,roll)
 vertical.crossVectors(right,forward)
 mat.makeBasis(right,vertical,forward.clone().negate())
 cam.quaternion.setFromRotationMatrix(mat)
 cam.updateMatrixWorld(true)
}
function groundIndex(x,y){
 const i=Math.round(1800+2*x),j=Math.round(2070-2*y)
 return i>=0&&j>=0&&i<3600&&j<3600?(j*3600+i)*4:-1
}
// The half-metre navigation cells are wider than a tread. Sample the
// exported walking faces directly, including the smooth central ramps.
const walkSurfaces=new Set(['relief/南天桥生活区梯脚','deck/一饭前阶','deck/B2台阶','deck/商铺外梯',
 'deck/E1北侧台阶','relief/音乐厅南阶','relief/A4 台地','relief/B3内庭平台','relief/B11露天剧场','relief/研究生宿舍北台地'])
const floorMeshes=[],footRay=new T.Raycaster(V(),V(0,0,-1)),footHits=[]
function surfaceHeight(x,y){
 footRay.ray.origin.set(x,y,cam.far)
 for(const mesh of floorMeshes){
  const box=mesh.geometry.boundingBox
  if(x<box.min.x||x>box.max.x||y<box.min.y||y>box.max.y)continue
  footHits.length=0
  footRay.intersectObject(mesh,false,footHits)
  if(footHits.length)return footHits[0].point.z
 }
}
function groundZ(x,y){
 const i=groundIndex(x,y)
 const base=siteLevel(x,y)
 if(i<0)return base
 const floor=walking?surfaceHeight(x,y):undefined
 const z=floor??(base+field[i]*.05)
 // Walk on the deck when approaching from above or a ramp. Leave the street below open.
 if((field[i+1]===24||floor!==undefined) && (!walking||pos.z<z+.32))return base
 return z
}
function freeSpace(x,y){
 const i=groundIndex(x,y)
 return i<0||field[i+1]===0||field[i+1]===24
}
function landNear(point){
 const x=point.x,y=point.y
 for(let d=0;d<126;d+=2.5){
  for(const a of [0,.42,-.42,1.12,-1.12,1.8,-1.8,PI]){
   const q=x-sin(yaw+a)*d,w=y-cos(yaw+a)*d
   if(freeSpace(q,w)){pos.x=q;pos.y=w;return}
  }
 }
 pos.x=x;pos.y=y
}
function eyeFloor(){
 const h=groundZ(pos.x,pos.y)
 if(walking)pos.z=h+1.72
 else pos.z=max(pos.z,h+.48)
}
let walkStartZ=0
function flyMode(on){
 $('#walkChange').hidden=!on
 walking=on
 $('#mode').textContent=on?'贴地步行':'自由飞行'
 $('#walk').setAttribute('aria-pressed',on)
}
const calcSpeed=()=>walking?3.45:clamp(2.55+max(altitude(),2)*.57,3.6,7200)
function interrupt(){
 focusFlight=null
 invalidate()
}
function moveAlong(d){
 interrupt()
 if(walking)pos.addScaledVector(V(sin(yaw),cos(yaw),0),d)
 else pos.addScaledVector(forward,d)
 eyeFloor()
}
function go(eye,y,p,animate=true,world=false){
 if(!world)eye.z+=siteLevel(eye.x,eye.y)
 held.clear();flyMode(false)
 if(!animate){pos.copy(eye);yaw=y;pitch=p;roll=0;orient();invalidate();return}
 const shortest=q=>atan2(sin(q),cos(q))
 focusFlight={from:pos.clone(),to:eye,start:performance.now(),duration:clamp(540+pos.distanceTo(eye)*.13,550,1280),a:yaw,d:shortest(y-yaw),p:pitch,e:shortest(p-pitch),z:roll,f:shortest(-roll)}
 invalidate()
}
function target(at,d,a,b){
 const v=V(sin(a)*cos(b),cos(a)*cos(b),sin(b))
 go(at.clone().addScaledVector(v,-d),a,b,true,true)
}
function home(animate=true){
 selected=null
 $('input').value=''
 go(V(333,-353,284),-.695,-.456,animate)
}
function overview(){
 selected=null
 go(V(-1450,485,5440),0,-PI/2)
}
function walk(){
 interrupt()
 if(walking){flyMode(false);message('已切换到自由飞行');return}
 const ground=groundZ(pos.x,pos.y)
 let gaze=.018
 if(hypot(pos.x-320.3,pos.y+196.49)<2.5 && selected?.name==='南门'){
  pos.set(311.5,-191.1,siteLevel(311.5,-191.1)+2.2);yaw=-1.022;gaze=.035
 }else if(pos.z>ground+18){
  const hit=intersect(.5,.5)
  const focus=hit&&hit.distanceTo(pos)<pos.z*3?hit:pos.clone()
  if(hypot(focus.x+292,focus.y-150)<45){
   pos.set(-299.96,153.62,siteLevel(-299.96,153.62)+8);yaw=2.064;gaze=-.042
  }else if(hypot(focus.x+233,focus.y-517)<42){
   pos.set(-233.2,517.02,siteLevel(-233.2,517.02)+8);yaw=-1.225;gaze=-.036
  }else if((!selected&&pos.distanceTo(V(333,-353,284+siteLevel(333,-353)))<3)||hypot(focus.x+70,focus.y-39)<48){
   pos.set(32,-24,siteLevel(32,-24)+4);yaw=-1.017;gaze=.112
  }else if(hypot(focus.x-305,focus.y+187)<45){
   pos.set(312.8,-191.95,siteLevel(312.8,-191.95)+3);yaw=-1.022;gaze=.062
  }else if(focus.x<85&&focus.x>5&&focus.y>115&&focus.y<375){
   pos.x=1;pos.y=clamp(focus.y,135,342);yaw=0
  }else{
   landNear(focus)
   if(hypot(pos.x-focus.x,pos.y-focus.y)>4)yaw=atan2(focus.x-pos.x,focus.y-pos.y)
  }
 }else if(!freeSpace(pos.x,pos.y))landNear(pos.clone())
 flyMode(true);pitch=gaze;roll=0;eyeFloor();walkStartZ=pos.z;message('步行模式 · 按 G 返回飞行')
}
function intersect(u,v){
 const ray=new T.Raycaster()
 ray.setFromCamera({x:u*2-1,y:1-v*2},cam)
 plane.constant=0
 const hit=ray.ray.intersectPlane(plane,V())
 if(!hit)return null
 for(let i=0;i<4;i++){
  plane.constant=-siteLevel(hit.x,hit.y)
  if(!ray.ray.intersectPlane(plane,hit))return null
 }
 return hit
}
function input(dt,now){
 let active=false
 if(focusFlight){
  const f=focusFlight,t=clamp((now-f.start)/f.duration,0,1),q=t*t*(3-2*t)
  pos.lerpVectors(f.from,f.to,q)
  pos.z+=Math.min(360,f.from.distanceTo(f.to)*.115)*sin(q*PI)
  yaw=f.a+q*f.d;pitch=f.p+q*f.e;roll=f.z+q*f.f
  if(t>=1)focusFlight=null
  active=true
 }
 const axis=(a,b)=>Number(held.has(a))-Number(held.has(b))
 if(held.size||stick[0]||stick[1]){
  const turn=1.24*dt
  yaw+=turn*axis('ArrowRight','ArrowLeft');pitch+=turn*axis('ArrowUp','ArrowDown')
  roll+=turn*axis('KeyC','KeyZ')
  orient()
  const boost=held.has('ShiftLeft')||held.has('ShiftRight')?4:held.has('KeyV') ? .165 : 1
  const amount=calcSpeed()*dt*boost
  const delta=V()
  const f=walking?V(sin(yaw),cos(yaw),0):forward
  const h=walking?V(cos(yaw),-sin(yaw),0):right
  delta.addScaledVector(f,axis('KeyW','KeyS')-stick[1])
  delta.addScaledVector(h,axis('KeyD','KeyA')+stick[0])
  const lift=axis('KeyE','KeyQ')+axis('Space','KeyX')
  if(lift&&walking)flyMode(false)
  delta.z+=lift
  if(delta.lengthSq()>1)delta.normalize()
  pos.addScaledVector(delta,amount)
  active=true
 }
 eyeFloor()
 return active
}
function getShadow(){
 const k=clamp(pos.z*.63,48,970)
 const here=intersect(.5,.5)
 const pt=here&&here.distanceTo(pos)<pos.z*3.1?here:pos.clone().addScaledVector(forward,38)
 pt.z=0
 const prev=scene.userData.last
 if(!prev||pt.distanceTo(prev.center)>prev.k*.36||k/prev.k>1.55||k/prev.k<.62){
  scene.userData.last={center:pt,k}
  sun.position.copy(pt).add(V(1500,-1160,1560));sun.target.position.copy(pt)
  const d=k*1.62
  const c=sun.shadow.camera;Object.assign(c,{left:-d,right:d,top:d,bottom:-d,near:450,far:4900});c.updateProjectionMatrix()
  renderer.shadowMap.needsUpdate=true
 }
}
// Metric contact shading for recesses and joins. Consume the resolved camera
// depth, so the neighbourhood stays local even across long sightlines.
let contact
function streetPass(){
 const w=canvas.width,h=canvas.height
 if(!contact){
  const rt=new T.WebGLRenderTarget(w,h,{depthTexture:new T.DepthTexture(w,h),samples:min(4,renderer.capabilities.maxSamples)})
  const screen=new T.Scene(),eye=new T.OrthographicCamera(-1,1,1,-1,0,1)
  const uniforms={colorTex:{value:rt.texture},depthTex:{value:rt.depthTexture},
   lakePlane:{value:new T.Vector4()},focal:{value:new T.Vector2()},metric:{value:new T.Vector4()},amount:{value:0}}
  const mat=new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms,
   vertexShader:`varying vec2 uv0;void main(){uv0=uv;gl_Position=vec4(position.xy,0.,1.);}`,
   fragmentShader:`
    varying vec2 uv0;
    uniform sampler2D colorTex,depthTex;
    uniform vec4 metric,lakePlane;
    uniform vec2 focal;
    uniform float amount;
    float eyeZ(vec2 p){
     float d=texture2D(depthTex,p).x;
     return metric.z/max(1.-d*metric.w,.000001);
    }
    // Use the resolved scene depth to trace a reflected sightline. Only
    // pixels on the lake plane participate. Missing/offscreen hits fade
    // into the base water colour without another render of the campus.
    vec3 reflection(vec3 base, float z){
     vec3 p=vec3((uv0*2.-1.)/focal,-1.)*z;
     if(abs(dot(lakePlane.xyz,p)+lakePlane.w)>.026||z>145.)return base;
     vec3 r=reflect(normalize(p),lakePlane.xyz);
     float grazing=dot(r,lakePlane.xyz);
     if(grazing<.012||grazing>.82)return base;
     float t=.48;
     float last=0.;
     for(int k=0;k<30;k++){
      vec3 q=p+t*r;
      vec2 uv=.5-.5*focal*q.xy/q.z;
      if(q.z>=0.||any(lessThan(uv,vec2(.002)))||any(greaterThan(uv,vec2(.998))))break;
      float gap=-q.z-eyeZ(uv);
      if(gap>=0.){
       // Refine the depth crossing before rejecting foreground silhouettes.
       float lo=last,hi=t;
       for(int j=0;j<5;j++){
        float mid=(lo+hi)*.5;
        q=p+mid*r;
        uv=.5-.5*focal*q.xy/q.z;
        if(-q.z>eyeZ(uv))hi=mid;
        else lo=mid;
       }
       if(abs(-q.z-eyeZ(uv))>1.6+hi*.035)break;
       float ripple=sin(p.y*61.+sin(p.x*6.))*sin(p.x*13.+p.y*17.);
       vec3 hit=texture2D(colorTex,uv+vec2(.001,.0025)*ripple).rgb;
       float weight=smoothstep(.0,.045,min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y)))*.61*(1.-smoothstep(.05,.82,grazing))*(1.-smoothstep(75.,145.,z));
       return mix(base,hit*vec3(.72,.81,.77),weight*amount);
      }
      last=t;
      t=t*1.18+.32;
      if(t>180.)break;
     }
     return base;
    }
    void main(){
     vec3 base=texture2D(colorTex,uv0).rgb;
     float z=eyeZ(uv0);
     vec2 pixel=1./metric.xy;
     float scale=1.10862*z/metric.y;
     float occlusion=0.;
     vec2 slope=vec2(dFdx(z),dFdy(z));
     if(z<75.){
      float rot=6.28318*fract(dot(mod(gl_FragCoord.xy,4.),vec2(.25,.5625)));
      vec2 dir=vec2(cos(rot),sin(rot));
      float radius=clamp(.91/scale,3.,42.);
      for(int i=0;i<12;i++){
       float f=(float(i)+1.)/12.;
       vec2 off=round(dir*(1.+radius*f*f));
       float dz=z-eyeZ(uv0+off*pixel);
       float r=length(off)*scale;
       float len=sqrt(r*r+dz*dz);
       float proj=dz+clamp(dot(off,slope),-r*1.8,r*1.8);
       occlusion+=clamp((proj-.004)/max(.003,len)-.12,0.,1.)*(1.-smoothstep(.24,1.37,len));
       dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
      }
      float fade=(1.-smoothstep(28.,75.,z))*amount;
      base*=1.-min(.58,.121*occlusion)*fade;
     }
     gl_FragColor=vec4(reflection(base,z),1.);
     #include <colorspace_fragment>
    }`})
  screen.add(new T.Mesh(new T.PlaneGeometry(2,2),mat))
  contact={rt,screen,eye,uniforms}
 }
 const {rt,screen,eye,uniforms}=contact
 rt.setSize(w,h)
 uniforms.metric.value.set(w,h,cam.near,1-cam.near/cam.far)
 uniforms.lakePlane.value.set(right.z,vertical.z,-forward.z,pos.z-lakeLevel()+.181)
 uniforms.focal.value.set(cam.projectionMatrix.elements[0],cam.projectionMatrix.elements[5])
 uniforms.amount.value=clamp((61-altitude())/22,0,1)
 renderer.setRenderTarget(rt);renderer.render(scene,cam)
 renderer.setRenderTarget(null);renderer.render(screen,eye)
}
function draw(){
 orient()
 cam.near=clamp(pos.z*.0018,.085,35);cam.far=max(22000,pos.z*2.2+18000);cam.updateProjectionMatrix()
 scene.userData.sky.position.copy(pos);scene.userData.sky.scale.setScalar(cam.far*.87/36500)
 scene.fog.density=1/(3200+pos.z*5.6)
 const inCity=pos.z<4600
 for(const {high} of foliage)high.count=0
 for(const {o,high,ms} of foliage){
  const d=o.boundingSphere.center.distanceTo(pos)
  o.visible=pos.z<2000&&d<max(960,pos.z*3.8)
  if(!o.visible)continue
  if(d>o.boundingSphere.radius+91&&o.count===ms.length)continue
  o.count=0
  for(const m of ms){
   const e=m.elements
   const near=(pos.x-e[12])**2+(pos.y-e[13])**2+(pos.z-e[14])**2<72**2
   const target=near?high:o
   target.setMatrixAt(target.count++,m)
  }
  o.instanceMatrix.needsUpdate=true
  high.instanceMatrix.needsUpdate=true
 }
 for(const obj of stands)obj.visible=inCity
 for(const obj of closeups)obj.visible=obj.geometry.boundingSphere.distanceToPoint(pos)<82
 getShadow()
 if(altitude()<61&&canvas.width*canvas.height<5100000&&renderer.capabilities.maxSamples>=2)streetPass()
 else renderer.render(scene,cam)
 hud()
}

function loop(now){
 const dt=clamp((now-previous)*.001,0,.12);previous=now
 if(input(dt,now)||dirty){draw();dirty=false}
 requestAnimationFrame(loop)
}
function coords(p){
 return [(info.lat+p.y/110745).toFixed(5),(info.lon+p.x/102485).toFixed(5)]
}
const pins=[]
function updateLabels(){
 $('#labels').hidden=!mapped
 if(!mapped)return
 let count=0
 const w=innerWidth,h=innerHeight,used=[],screen=V()
 const big=pos.z>1250
 const all=selected?[selected,...places]:places
 for(const t of all){
  const is=t===selected
  if(!is){
   if(t.rank===0&&(t.name.startsWith('广州')?pos.z<2000:!big))continue
   if(t.rank===6&&pos.z>290||t.rank===3&&big||t.rank===5&&pos.z>3500||t.rank===2&&pos.z>2150)continue
  }
  const d=t.p.distanceTo(pos)
  if(!is&&d>max(t.rank<2?1770:720,pos.z*3.75))continue
  screen.copy(t.p).project(cam)
  if(abs(screen.z)>=1||abs(screen.x)>1||abs(screen.y)>1)continue
  const x=(screen.x+1)*w*.5,y=(1-screen.y)*h*.5
  const s=10+Array.from(t.name).reduce((v,c)=>v+(c.charCodeAt(0)>255?7.4:4.3),0)
  if(!is&&(x<s||x>w-s||y<20||y>h-43||x<360&&y<113||x>w-85&&y<480||x>w-210&&y>h-195))continue
  if(used.some(([a,b,e])=>abs(a-x)<e+s+9&&abs(b-y)<31))continue
  if(!is&&pos.z<32&&d>155)continue
  used.push([x,y,s])
  let node=pins[count]
  if(!node){
   node=document.createElement('button');$('#labels').append(node);pins.push(node)
   node.onclick=()=>visit(node.place)
  }
  node.hidden=false;node.place=t;node.className=is?'picked':t.kind
  if(node.textContent!==t.name)node.textContent=t.name
  node.style.transform='translate('+x.toFixed(1)+'px,'+y.toFixed(1)+'px) translate(-50%,-50%)'
  count++
  if(count>=(w<640?9:24))break
 }
 for(let j=count;j<pins.length;j++)pins[j].hidden=true
}
function mini(){
 const el=$('#mini canvas'),ctx=el.getContext('2d')
 const w=el.width,h=el.height
 miniSpan=clamp(pos.z*4.75,1250,12000)
 const a=miniMap.width,g=miniSpan/info.span*a
 ctx.fillStyle='#bdcfc7';ctx.fillRect(0,0,w,h)
 ctx.drawImage(miniMap,(pos.x/info.span+.5)*a-g/2,(.5-pos.y/info.span)*a-g*h/(2*w),g,g*h/w,0,0,w,h)
 ctx.save();ctx.translate(w/2,h/2);ctx.rotate(yaw)
 const grad=ctx.createLinearGradient(0,0,0,-102)
 grad.addColorStop(0,'#0b5bffcc');grad.addColorStop(1,'#3279ee00')
 ctx.fillStyle=grad;ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(-69,-103);ctx.lineTo(69,-103);ctx.closePath();ctx.fill()
 ctx.strokeStyle='#fff';ctx.fillStyle='#115fe5';ctx.lineWidth=4
 ctx.beginPath();ctx.moveTo(0,-22);ctx.lineTo(-13,12);ctx.lineTo(0,8);ctx.lineTo(13,12);ctx.closePath();ctx.fill();ctx.stroke();ctx.restore()
}
function hud(){
 const [lat,lon]=coords(pos)
 $('#pos').textContent=lat+'° N   '+lon+'° E'
 $('#alt').textContent=altitude().toFixed(altitude()<30?1:0)+' m  ·  '+Math.round(asin(sin(pitch))/deg)+'°'
 if(walking){
  const change=Math.round((pos.z-walkStartZ)*10)/10
  $('#walkChange').textContent='较步行起点  '+(change>0?'+':'')+change.toFixed(1)+' m'
 }
 $('#bearing svg').style.transform='rotate('+(-yaw)+'rad)'
 const a=intersect(.49,.5),b=intersect(.51,.5)
 $('#scale').hidden=!(a&&b&&a.distanceTo(pos)<14000)
 if(a&&b){
  const m=a.distanceTo(b)/(innerWidth*.02)
  const unit=10**Math.floor(Math.log10(m*109)),k=[5,2,1].find(k=>k*unit<=m*109)||1
  const dist=unit*k
  $('#scale span').textContent=dist>=1000?dist/1000+' km':Number(dist.toPrecision(3))+' m'
  $('#scale i').style.width=dist/m+'px'
 }
 updateLabels();mini()
}
function visit(t){
 selected=t;$('#results').hidden=true;$('input').value=t.name;$('input').blur()
 if(t.name==='广州大学城'){overview();return}
 if(t.name==='南门'){go(V(320.3,-196.49,5.49),-1.022,-.143);return}
 if(t.name==='南天桥体育馆口'){go(V(-220.8,116.6,2.25),-1.16039,0.08832);return}
 if(t.name==='南天桥生活区口'){go(V(-363.8,193.7,2.25),2.15611,0.08637);return}
 if(t.name==='北天桥网球场口'){go(V(-143.2,491.6,2.17),-1.23529,0.06699);return}
 if(t.name==='北天桥二饭口'){go(V(-305,543.3,2.1),1.93772,0.14832);return}
 if(t.name==='北天桥梯道'){go(V(-270.84,530.56,7.83),-1.22542,-0.239);return}
 if(t.name==='二饭门前广场'){go(V(-298.125,540.379,2.03),0.5547,0.00229);return}
 if(t.name==='北天桥桥面'){go(V(-270.84,530.56,7.81),1.91616,-0.01078);return}
 if(t.name==='南天桥桥下'){go(V(-293.62,123,2.16),0.0558,0.09064);return}
 if(t.name==='北天桥桥下'){go(V(-234.7,491,2.1),0.06529,0.10326);return}
 if(t.name==='南天桥'){go(V(-264,200,32),-2.59222,-0.45347);return}
 if(t.name==='北天桥'){go(V(-250,465,34),0.31597,-0.49027);return}
 if(t.name==='博学广场'){go(V(1,355,11),3.1225,-.057);return}
 if(t.name==='医保中心'){go(V(-256,650,3),.464,.12);return}
 if(t.name==='C8 宿舍'){go(V(-526,385,2.04),3.14159,.238);return}
 if(t.name==='C10 宿舍'){go(V(-459,527,15),-1.571,.026);return}
 if(t.name==='交流中心 · 大学城中心酒店'){go(V(94,826,2.13),-2.1996,.254);return}
 if(t.name==='第一饭堂'){go(V(-364,193,6.3),.45334,-.02051);return}
 if(t.name==='生活区环路 · 一饭段'){go(V(-376.4,219.5,1.85),-.46,-.035);return}
 if(t.name==='教学区环路 · 东段'){go(V(230.6,94.3,1.85),-.49,.015);return}
 if(t.name==='教学区环路 · 体育馆段'){go(V(-108.3,159.2,1.85),0,-.025);return}
 if(t.name==='C10 林荫路'){go(V(-514,557.92,1.93),1.571,.025);return}
 if(t.name==='A4 教学主楼'){go(V(15,318,30),-0.07827,-0.17415);return}
 if(t.name==='A4 内庭'){go(V(-3,397,62),0.08314,-0.88337);return}
 if(t.name==='A4 南门平台'){go(V(8.9,386.4,5.91),-0.34968,0.13307);return}
 if(t.name==='A4 西翼'){go(V(-95,478,24),2.23322,-0.24716);return}
 if(t.name==='A4 北阶'){go(V(-3,484,8.7),3.00904,0.06599);return}
 if(t.name==='A4 与 A5 连廊'){go(V(46,414,14.7),-0.34302,-0.09056);return}
 if(t.name==='A5'){go(V(39,352,18),0.17985,0.06698);return}
 if(t.name==='韵湖弧岸'){go(V(40,337,7.4),-0.51239,-0.12732);return}
 if(t.name==='图书馆'){go(V(43.5096,-26.6066,27.0000),-1.0220,-0.0938);return}
 if(t.name==='图书馆正门'){go(V(-28.6259,22.1937,4.5000),-1.1590,0.1857);return}
 if(t.name==='图书馆采光顶'){go(V(-59.8173,24.8574,78.0000),-0.6899,-0.9827);return}
 if(t.name==='图书馆西立面'){go(V(-164.4147,108.7465,22.0000),2.1917,-0.0103);return}
 if(t.name==='音乐厅'){go(V(-156.0000,10.0000,16.0000),1.3685,-0.1740);return}
 if(t.name==='音乐厅南阶'){go(V(-96.9000,-21.5500,3.7700),-0.9161,-0.0357);return}
 if(t.name==='文雍广场旗台'){go(V(63.6042,-43.5833,32.0000),-0.9701,-0.3722);return}
 if(t.name==='韵湖折桥'){go(V(18.5000,252.4000,2.2300),1.5127,-0.0156);return}
 if(t.name==='韵湖西岸台阶'){go(V(15.5000,203.0000,2.1000),0.0639,0.0104);return}
 if(t.name==='韵湖北段'){go(V(33.0000,313.0000,3.3800),-0.1098,0.0907);return}
 if(t.name==='法学院题字石'){go(V(81.0000,182.0000,2.3600),1.6041,0.1322);return}
 if(t.name==='B11 露天剧场'){go(V(145.0000,384.4000,12.0000),0.5354,-0.3333);return}
 if(t.name==='B3 内庭'){go(V(285.6000,-36.4000,13.5000),0.7581,-0.6331);return}
 if(t.name==='B5 内庭'){go(V(220.0000,6.0000,28.0000),0.5880,-1.3126);return}
 if(t.name==='B7 内庭'){go(V(157.0000,46.0000,30.0000),-0.1419,-1.3316);return}
 if(t.name==='启悟未来石'){go(V(304.0000,-75.0000,2.4500),-1.3258,-0.0787);return}
 if(t.name==='国际教育学院门厅'){go(V(332.5335,-81.0922,4.2000),1.2739,0.1535);return}
 if(t.name==='B3'){go(V(288.8858,-154.3859,5.0000),-0.3785,0.1317);return}
 if(t.name==='南门中轴'){go(V(320.3596,-196.8410,13.1000),-1.0127,-0.0939);return}
 if(t.name==='B1 前校道'){go(V(310.8462,-112.7236,2.1600),0.5822,0.0223);return}
 if(t.name==='泳池西侧绿坡'){go(V(-243.0000,309.0000,2.7000),2.1910,-0.0465);return}
 if(t.name==='体育馆东侧绿坡'){go(V(-127.0000,168.0000,3.0000),0.1489,-0.0316);return}
 if(t.name==='E2 与 E3 北台阶'){go(V(342,951,74),-3.084,-.414);return}
 if(t.name==='生活区田径场'){go(V(-247,258,148),-.615,-.69);return}
 if(t.name==='南区田径场'){go(V(-95,-212,116),-.82,-.57);return}
 if(t.name==='C6 南排球场'){go(V(-472,244,58),-.19,-1.352);return}
 if(t.name==='西三门羽毛球场'){go(V(-518,385,89),.03,-1.366);return}
 if(t.name==='中心酒店网球场'){go(V(-127,715,107),.862,-.71);return}
 if(t.name==='西亚兴安超市'){go(V(-404.6,251.8,3.1),-.831,.177);return}
 if(t.name==='书韵香咖啡店'){go(V(259,523,7),.435,-.107);return}
 if(t.name==='B12 南广场'){go(V(166,-599,92),-.54,-.757);return}
 if(t.name==='B13 东广场'){go(V(202,-431,83),-1.108,-.691);return}
 if(t.name==='体育馆'){go(V(-95,133,74),-.72,-.387);return}
 if(t.name==='第二冷站'){go(V(-154,714,77),-.607,-.613);return}
 if(t.name==='中心酒店泳池'){go(V(-98,719,65),.81,-.758);return}
 if(t.name==='一方亭'){go(V(183,506,6),-.578,-.07);return}
 if(t.name==='湖心岛折桥'){go(V(230,584,18),-2.36,-.44);return}
 if(t.name==='琴湖'||t.name==='湖心岛'){go(V(160,409,138),.32,-.807);return}
 if(t.name==='阶梯瀑布'){go(V(102,507,13),-2.92,-.178);return}
 if(t.name==='月湖'){go(V(34,-230,115),-.7,-.63);return}
 if(t.name==='韵湖'){go(V(-25,49,136),.1,-.415);return}
 if(t.name==='网球场'){go(V(-79,294,108),-.96,-.667);return}
 if(t.name==='游泳场'){go(V(-165,381,2.3),-2.93,.03);return}
 if(t.name==='八角亭'){go(V(287,532,22),.46,-.55);return}
 if(t.name==='雅乐黄公祠'||t.name==='应麟黄公祠'){go(V(297,515,11),.4,-.27);return}
 if(t.name==='仁厚里休闲空间'){go(V(256,530,8),.63,-.14);return}
 if(t.name==='仁厚里美育基地'){go(V(260,492,36),.5,-.447);return}
 if(t.name==='B13 医学院楼'){go(V(90,-256,57),-2.906,-.248);return}
 if(t.name==='B12'){go(V(182,-560,83),-.628,-.517);return}
 const d=t.rank===0?965:t.kind==='road'||t.kind==='district'?490:t.rank===6?170:240
 target(V(t.p.x,t.p.y,t.p.z*.55+siteLevel(t.p.x,t.p.y)*.45),d,t.rank===0?-.38:-.57,t.rank===0?-1.11:-.68)
}
const pinSVG='<svg viewBox="0 0 24 24"><path d="M20 10Q20 15 12 22Q4 15 4 10A8 8 0 0 1 20 10Z"/><circle cx="12" cy="10" r="2.5"/></svg>'
function search(){
 const query=$('input').value.toLowerCase().replace(/\s/g,'')
 const res=$('#results');res.replaceChildren();res.hidden=false
 const digits=query.match(/^(-?\d+\.\d+)[,，](-?\d+\.\d+)$/)
 let hits
 if(digits){
  let [a,b]=digits.slice(1).map(Number);if(a>90)[a,b]=[b,a]
  const p=V((b-info.lon)*102485,(a-info.lat)*110745,0)
  p.z=siteLevel(p.x,p.y)
  hits=max(abs(p.x),abs(p.y))<6600?[{name:'坐标位置',kind:'poi',rank:2,p}]:[]
 }else if(query){
  const score=t=>{const s=t.name.toLowerCase().replace(/\s/g,'');return s===query?0:s.startsWith(query)?1:s.includes(query)?2:3}
  hits=places.filter(t=>(t.name+t.alias).toLowerCase().replace(/\s/g,'').includes(query)).sort((a,b)=>score(a)-score(b)||a.rank-b.rank||a.p.distanceTo(pos)-b.p.distanceTo(pos))
 }else hits=['华南理工大学 · 大学城校区','南门','C10 林荫路','仁厚里美育基地','B13 医学院楼','南天桥','北天桥','韵湖','广州大学城'].map(n=>places.find(t=>t.name===n)).filter(Boolean)
 for(const t of hits.slice(0,15)){
  const btn=document.createElement('button');btn.type='button';btn.innerHTML=pinSVG
  btn.append(document.createTextNode(t.name))
  const small=document.createElement('small'),d=hypot(t.p.x-pos.x,t.p.y-pos.y)
  small.textContent=d<1000?Math.round(d)+' m':(d/1000).toFixed(1)+' km'
  btn.append(small);btn.onclick=()=>visit(t);res.append(btn)
 }
 if(!hits.length)res.innerHTML='<div>没有找到匹配地点，试试楼号或站名。</div>'
}

function controls(){
 const input=$('input'),res=$('#results')
 const clear=()=>{held.clear();stick=[0,0];pointers.clear();$('#stick i').style.transform=''}
 addEventListener('blur',clear)
 document.addEventListener('visibilitychange',clear)
 input.onfocus=()=>{clear();input.select();search()}
 input.oninput=search
 $('form').onsubmit=e=>{e.preventDefault();if(res.hidden)search();else res.querySelector('button')?.click()}
 document.addEventListener('pointerdown',e=>{if(!$('#search').contains(e.target)){res.hidden=true;input.blur()}},true)
 $('#mini').onclick=e=>{
  const b=$('#mini').getBoundingClientRect()
  const x=pos.x+((e.clientX-b.left)/b.width-.5)*miniSpan,y=pos.y-((e.clientY-b.top)-b.height/2)/b.width*miniSpan
  selected=null;target(V(x,y,siteLevel(x,y)),max(180,min(3800,pos.z*1.16)),yaw,-1.04)
 }
 function lock(){
  if(document.pointerLockElement===canvas){document.exitPointerLock();return}
  canvas.requestPointerLock?.()?.catch(()=>message('浏览器未启用鼠标锁定，可按住左键转向'))
 }
 function level(){interrupt();roll=0;pitch=0}
 function toggle(){ $('#guide').hidden=!$('#guide').hidden }
 function escape(){
  $('#guide').hidden=true;res.hidden=true;input.blur();document.body.classList.remove('clean');interrupt();clear()
 }
 $('#walk').onclick=walk;$('#home').onclick=$('#logo').onclick=()=>home()
 $('#bearing').onclick=()=>{interrupt();yaw=0;roll=0}
 $('#region').onclick=overview;$('#lock').onclick=lock
 $('#help').onclick=$('#more').onclick=$('#close').onclick=toggle
 $('#season').onclick=e=>{
  spring=!spring;flowerState.value=spring?1:0;e.currentTarget.setAttribute('aria-pressed',spring)
  invalidate();message(spring?'春季花木 · 按校方赏花指南分区':'常绿景观 · 隐藏春季花色')
 }
 $('#marks').onclick=e=>{mapped=!mapped;e.currentTarget.setAttribute('aria-pressed',mapped);invalidate()}
 $('#plus').onclick=()=>moveAlong(calcSpeed()*.54)
 $('#minus').onclick=()=>moveAlong(-calcSpeed()*.54)
 function look(x,y,ratio){
  interrupt();yaw+=ratio*x;pitch-=ratio*y
 }
 document.addEventListener('pointerlockchange',()=>{
  const locked=document.pointerLockElement===canvas
  $('#lock').setAttribute('aria-pressed',locked);$('#dot').hidden=!locked;clear()
  if(locked)message('鼠标已锁定 · Esc 释放')
 })
 document.addEventListener('mousemove',e=>{if(document.pointerLockElement===canvas)look(e.movementX,e.movementY,.0023)})
 canvas.oncontextmenu=e=>e.preventDefault()
 canvas.onpointerdown=e=>{
  interrupt()
  if(document.pointerLockElement===canvas)return
  canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,e)
 }
 canvas.onpointerup=canvas.onlostpointercapture=canvas.onpointercancel=e=>pointers.delete(e.pointerId)
 canvas.onpointermove=e=>{
  if(!pointers.has(e.pointerId)||document.pointerLockElement===canvas)return
  const p=pointers.get(e.pointerId)
  pointers.set(e.pointerId,e)
  const dx=e.clientX-p.clientX,dy=e.clientY-p.clientY
  if(pointers.size>1){
   const other=[...pointers.values()].find(t=>t.pointerId!==e.pointerId)
   const size=t=>max(2,hypot(t.clientX-other.clientX,t.clientY-other.clientY))
   moveAlong(clamp(Math.log(size(e)/size(p)),-.18,.18)*calcSpeed()*2.05)
   return
  }
  if(e.buttons===2||e.buttons===4||e.shiftKey){
   interrupt()
   const a=clamp((altitude()+5)*1.56/innerHeight,.008,100)
   pos.x-=a*(cos(yaw)*dx-sin(yaw)*dy);pos.y+=a*(sin(yaw)*dx+cos(yaw)*dy)
  }else look(dx,dy,e.pointerType==='touch'?.005:.0039)
 }
 canvas.onwheel=e=>{
  e.preventDefault()
  moveAlong(clamp(-e.deltaY*(e.deltaMode?.078:.0036),-.59,.59)*calcSpeed())
 }
 canvas.ondblclick=e=>{
  if(document.pointerLockElement)return
  const dest=intersect(e.clientX/innerWidth,e.clientY/innerHeight)
  if(dest&&dest.distanceTo(pos)<12000){
   selected=null;target(dest,max(15,pos.z*.72),yaw,-.66)
  }
 }
 const navKeys='KeyW KeyS KeyA KeyD KeyQ KeyE KeyZ KeyC Space KeyX ArrowUp ArrowDown ArrowLeft ArrowRight ShiftLeft ShiftRight KeyV'.split(' ')
 addEventListener('keydown',e=>{
  if(e.code==='Escape'){escape();return}
  if(e.target===input||e.altKey||e.metaKey)return
  if(e.ctrlKey&&['KeyR','KeyW','KeyS','KeyF','KeyC'].includes(e.code))return
  if(navKeys.includes(e.code)){e.preventDefault();held.add(e.code);interrupt();return}
  if(e.repeat)return
  switch(e.code){
   case 'Home':home();break
   case 'KeyR':level();break
   case 'KeyF':lock();break
   case 'KeyB':$('#season').click();break
   case 'KeyH':document.body.classList.toggle('clean');break
   case 'KeyG':walk();break
   case 'Slash':e.preventDefault();input.focus();break
  }
 })
 addEventListener('keyup',e=>held.delete(e.code))
 const pad=$('#stick')
 pad.onpointerdown=e=>{interrupt();pad.setPointerCapture(e.pointerId);pad.onpointermove(e)}
 pad.onpointermove=e=>{
  if(!pad.hasPointerCapture(e.pointerId))return
  const b=pad.getBoundingClientRect(),x=e.clientX-b.left-b.width/2,y=e.clientY-b.top-b.height/2,d=max(30,hypot(x,y))
  stick=[x/d,y/d];$('#stick i').style.transform='translate('+stick[0]*30+'px,'+stick[1]*30+'px)'
 }
 pad.onlostpointercapture=()=>{stick=[0,0];$('#stick i').style.transform=''}
 for(const [id,key] of [['#rise','KeyE'],['#sink','KeyQ']]){
  const b=$(id)
  b.onpointerdown=e=>{interrupt();b.setPointerCapture(e.pointerId);held.add(key)}
  b.onlostpointercapture=b.onpointerup=()=>held.delete(key)
 }
}
async function boot(){
 setup()
 info=window.PLACES||await(await fetch('places.json')).json()
 await groundMap()
 await Promise.all([loadTexture('land'),loadTexture('horizon'),loadMesh('campus.gz',false).then(()=>loadMesh('region.gz',true))])
 addGround();facades();controls();home(false)
 function inspect(){
  const v=location.hash.slice(1).split(',').map(Number)
  if(v.length!==5||!v.every(Number.isFinite)||abs(v[0])>1500||abs(v[1])>1500||v[2]<1||v[2]>600||abs(v[3])>6.29||abs(v[4])>1.57)return
  interrupt();selected=null;go(V(...v.slice(0,3)),v[3],v[4],false)
 }
 addEventListener('hashchange',inspect);inspect()
 $('progress').value=5
 draw()
 $('#loading').hidden=true;dirty=false
 requestAnimationFrame(loop)
}
boot().catch(e=>{console.error(e);$('#loading span').textContent='地图加载失败，请用支持 WebGL 2 的新版 Edge 或 Chrome 打开'})
