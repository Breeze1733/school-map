import * as T from 'three'
const $=s=>document.querySelector(s), V=(...a)=>new T.Vector3(...a)
const {sin,cos,PI,atan2,hypot,min,max,abs}=Math, deg=PI/180,clamp=T.MathUtils.clamp
const up=V(0,0,1),right=V(),forward=V(),vertical=V(),mat=new T.Matrix4()
const cam=new T.PerspectiveCamera(58,1,.18,48000),pos=cam.position
const scene=new T.Scene(), textures={}, stands=[], foliage=[], closeups=[]
let terrain,renderer,canvas,sun
const bin=window.DATA||{}
let pending=false
function invalidate(){
 if(pending)return
 pending=true
 requestAnimationFrame(()=>{pending=false;if(grade&&ready)draw()})
}
let ready=false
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
 $('progress').value++
}
const noiseGLSL=`
   float patchNoise(vec2 p){
    vec2 cell=floor(p),t=fract(p);
    t=t*t*(3.-2.*t);
    vec4 v=dot(cell,vec2(37.,151.))+vec4(0.,37.,151.,188.);
    vec4 n=fract(sin(v)*8953.12);
    return mix(mix(n.x,n.y,t.x),mix(n.z,n.w,t.x),t.y);
   }
`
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
 const hemi=new T.HemisphereLight(0xe1efff,0xdac4ae,1.54);hemi.position.copy(up);scene.add(hemi)
 sun=new T.DirectionalLight(0xfff0db,2.58);sun.castShadow=true
 sun.shadow.mapSize.setScalar(min(renderer.capabilities.maxTextureSize,innerWidth<700?2048:4096))
 sun.shadow.bias=-.000018;sun.shadow.normalBias=.055
 scene.add(sun,sun.target)
 const sky=new T.Mesh(new T.SphereGeometry(36500,36,18),new T.ShaderMaterial({
  side:T.BackSide,depthWrite:false,
  vertexShader:`varying vec3 direction;
   void main(){direction=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`varying vec3 direction;
   ${noiseGLSL}
   void main(){
    vec3 d=normalize(direction);
    float h=pow(max(d.z,0.),.53);
    vec3 col=mix(vec3(.565,.716,.807),vec3(.089,.34,.64),h);
    float sp=max(0.,dot(d,normalize(vec3(.76,-.55,.86))));
    // A fixed angular cloud field follows the horizon as the map turns.
    if(d.z>.015){
     vec2 p=d.xy*2.15/(.09+d.z);
     float air=0.;
     float weight=.52;
     for(int i=0;i<5;i++){
      air+=weight*patchNoise(p);
      p=mat2(1.72,1.13,-1.13,1.72)*p+3.4;
      weight*=.5;
     }
     col=mix(col,vec3(.86,.9,.92),smoothstep(.48,.76,air)*smoothstep(.015,.24,d.z)*.72);
    }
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
 const field=ctx.getImageData(0,0,3600,3600).data
 // Upload only contact shade. A decoded blob image can be evicted between
 // revoking its URL and the first WebGL draw of this large scene.
 const shade=new Uint8Array(3600*3600)
 for(let i=0;i<shade.length;i++)shade[i]=field[4*i+2]
 terrain=new T.DataTexture(shade,3600,3600,T.RedFormat)
 terrain.flipY=true
 terrain.magFilter=T.LinearFilter;terrain.minFilter=T.LinearMipmapLinearFilter
 terrain.generateMipmaps=true;terrain.needsUpdate=true
}
// Mesh heights use the relative site datum.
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
// The surveyed rings are a raised, rigid forecourt. Do not drape one
// edge into the lower lakeshore. Blend the south apron back to the avenue
// between the two flights and leave the lake and its banks unchanged.
function plazaBase(x,y,z,base){
 const t=clamp((Math.hypot(x,y)-60)/15,0,1)
 return base+(grade.floors['block/图书馆']-base)*(1-t*t*(3-2*t))*clamp(z,0,1)
}
function addGround(){
 for(const [id,width,z] of [['horizon',73500,-.83],['land',13200,-.29]]){
  // Subdivide the regional planes so clipping a 73.5 km triangle near the
  // camera cannot put it above a bridge or lake in the depth buffer.
  const n=id==='land'?768:128
  const g=new T.PlaneGeometry(width,width,n,n)
  if(id==='land'){
   // Concentrate vertices around the campus while preserving regional UVs.
   const {position,uv}=g.attributes
   const axis=t=>Math.sign(t)*(abs(t)<=320?abs(t)*3:960+(abs(t)-320)*(width/2-960)/64)
   for(let i=0;i<position.count;i++){
    const x=axis(i%(n+1)-n/2),y=axis(n/2-Math.floor(i/(n+1)))
    // The campus surface already has a cut for the concert hall ramp.
    // Keep this coarser land underlay below the opening as well.
    const cut=x>=-135&&x<=-102&&y>=15&&y<=36
    position.setXYZ(i,x,y,siteLevel(x,y)-(cut?3.6:0))
    uv.setXY(i,x/width+.5,y/width+.5)
   }
  }
  const ground=new T.Mesh(g,new T.MeshLambertMaterial({map:textures[id]}))
  // Tone down the cream and bright yellow road symbols outside campus.
  // Keep the underlying mapped land cover and alignments unchanged.
  if(id==='land')ground.material.onBeforeCompile=shader=>{
   shader.fragmentShader=noiseGLSL+shader.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
    vec3 c=diffuseColor.rgb;
    float paved=smoothstep(.7,.87,c.r)*smoothstep(.53,.64,c.g);
    float water=smoothstep(.04,.23,c.b-c.r);
    vec2 p=vMapUv*13200.;
    float grain=patchNoise(p*.029)+.5*patchNoise(p*.095)-.75;
    c*=vec3(.49,.55,.51)*(1.+.22*grain);
    c=mix(c,vec3(.155,.171,.176),.91*paved);
    diffuseColor.rgb=mix(c,vec3(.052,.154,.165),.65*water);`)
  }
  ground.position.z=z;ground.receiveShadow=true;scene.add(ground)
 }
}
const lakeMask={value:false}
// Capture one outward view from the entrance for the library glazing.
// The source is the map itself. Reuse it while orbiting the static campus.
const libraryCentre=V(-57,35,28),plazaView={value:null},hasPlaza={value:false}
function capturePlaza(){
 const eye=new T.PerspectiveCamera(100,2,.15,430)
 const axis=V(278,-170,0).normalize()
 eye.position.copy(axis).multiplyScalar(-56)
 eye.position.z=grade.floors['block/图书馆']+9
 eye.up.copy(up);eye.lookAt(eye.position.clone().add(axis))
 const target=new T.WebGLRenderTarget(768,384,{generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter})
 const sky=scene.userData.sky
 sky.position.copy(eye.position)
 sky.scale.setScalar(eye.far*.87/36500)
 renderer.setRenderTarget(target)
 renderer.render(scene,eye)
 renderer.setRenderTarget(null)
 sky.position.copy(pos);sky.scale.setScalar(cam.far*.87/36500)
 plazaView.value=target.texture
 hasPlaza.value=true
}
const libraryGLSL=`
   uniform sampler2D uPlaza;
   uniform bool hasPlaza;
   // World-space joints with subpixel coverage. Fade unresolved pattern
   // variation independently from the slow variations in the stone.
   vec3 stoneFinish(vec2 p,vec2 tiles,vec3 color,float facade){
    vec2 width=max(fwidth(tiles),vec2(.0001));
    vec2 seam=abs(fract(tiles+.5)-.5);
    vec2 coverage=1.-smoothstep(vec2(.002),.008+width*.65,seam);
    coverage*=min(vec2(1.),.036/width);
    float joint=max(coverage.x,coverage.y);
    float fade=1.-smoothstep(.21,.88,max(width.x,width.y));
    float panel=fract(sin(dot(floor(tiles),vec2(71.293,29.357)))*4375.32)-.5;
    float stain=patchNoise(p*.46)+.52*patchNoise(p*1.78)+.3*patchNoise(p*5.3)-.91;
    float grain=(patchNoise(p*49.)-.5)*(1.-smoothstep(.007,.06,length(fwidth(p))));
    float wash=patchNoise(p*vec2(8.1,.42))-.5;
    color*=1.+(.19+.15*facade)*panel*fade+(.29-.16*facade)*stain+.52*grain;
    color*=1.-(.39+.31*facade)*joint+.12*wash*facade;
    return color;
   }
`
function surfaces(city){
 const material=new T.MeshLambertMaterial({flatShading:true,vertexColors:true,side:T.DoubleSide})
 material.shadowSide=T.DoubleSide
 material.customProgramCacheKey=()=>city?'regional-v2':'campus-v7'
 material.onBeforeCompile=shader=>{
  shader.uniforms.uBase={value:terrain}
  shader.uniforms.lakeMask=lakeMask
  shader.uniforms.uPlaza=plazaView;shader.uniforms.hasPlaza=hasPlaza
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
   if(vWall>19.5){
    vec2 p=vSite.xy+vec2(120.,6.);
    if(vWall<20.5){
     // Panel joints follow the actual curved mesh. Keep the finer grain
     // and rain marks continuous across its many changes of normal.
     vec2 d=vec2(dot(p,vec2(.74,.67)),vSite.z);
     float patches=patchNoise(p*.67+vSite.z*.18)-.5;
     float streaks=patchNoise(p*6.4+vSite.z*.09)-.5;
     float grain=(patchNoise(31.*vec2(d.x+p.y*.6,d.y))-.5)*(1.-smoothstep(.014,.08,length(fwidth(d))));
     diffuseColor.rgb*=vec3(.97,.99,1.05)+.21*patches+.16*streaks+.32*grain;
     diffuseColor.rgb*=.68+.32*smoothstep(.13,.94,vSite.z);
    }else if(vWall<21.5){
     vec2 paving=mat2(.89,-.456,.456,.89)*p;
     diffuseColor.rgb=stoneFinish(paving,paving/.244,diffuseColor.rgb,0.);
    }else if(vWall<22.5){
     vec3 ray=(vec4(reflect(-normalize(vViewPosition),normal),0.)*viewMatrix).xyz;
     float sky=smoothstep(-.09,.13,ray.z);
     float gloss=pow(1.-abs(dot(normalize(vViewPosition),normal)),3.);
     diffuseColor.rgb*=.45;
     totalEmissiveRadiance+=mix(vec3(.011,.019,.012),vec3(.09,.12,.17),sky)*(.22+.57*gloss);
    }else{
     float shade=smoothstep(-2.85,.13,vSite.z);
     diffuseColor.rgb*=.46+.54*shade+.18*(patchNoise(p*6.)-.5);
    }
   }else if(vWall>13.5){
    vec2 axis=normalize(vec2(278.,-170.));
    vec2 side=vec2(-axis.y,axis.x);
    vec2 local=vec2(dot(axis,vSite.xy),dot(side,vSite.xy));
    float radius=length(local);
    float angle=atan(local.y,-local.x);
    float h=vSite.z;
    if(vWall<14.5){
     // Polar distance is continuous through all segments of the curved facade.
     bool arc=abs(radius-67.5)<.09&&abs(dot(normalWorld.xy,normalize(vSite.xy)))>.999;
     vec2 p=vec2(arc?67.5*angle:along,h-5.88);
     if(abs(normalWorld.z)>.75)p=local;
     vec2 unit=vec2(1.229,4.504/6.);
     if(h>=12.33&&h<=13.38&&local.x> -66.1&&abs(local.y)<12.86){
      p.y=h-12.34;unit=vec2(1.0264,.515);
     }
     diffuseColor.rgb=stoneFinish(p,p/unit,diffuseColor.rgb,1.);
     // Shelter behind the colonnade and the lower lip of the roof.
     if(h>28.39&&h<33.67&&radius<83.){
      float depth=smoothstep(67.5,75.8,radius);
      diffuseColor.rgb*=1.-depth*(.19+.39*smoothstep(31.7,33.67,h));
     }
     if(radius>67.5&&radius<68.1&&h>5.88&&h<28.4)
      diffuseColor.rgb*=1.-.48*smoothstep(67.5,67.89,radius);
    }else if(vWall<15.5){
     // Slabs run along each ring. Use an integral number per row so
     // that cuts meet at the axis, including across the atan branch.
     float row=floor(radius/.49);
     float cuts=floor((row+.5)*.49*6.283185/.89+.5);
     vec2 tiles=vec2(angle*cuts/6.283185,radius/.49);
     diffuseColor.rgb=stoneFinish(local,tiles,diffuseColor.rgb,0.);
     float shade=texture2D(uBase,gridUV).r;
     diffuseColor.rgb*=vec3(.96,.99,1.04)*(.57+.43*shade);
    }else if(vWall<16.5){
     // Project a reflected world ray toward the plaza or the ground.
     // Approximate parallax with the actual glass height and lateral offset.
     vec3 ray=(vec4(reflect(-normalize(vViewPosition),normal),0.)*viewMatrix).xyz;
     float t=clamp((h-1.96)/max(.01,-ray.z),6.,78.);
     vec3 q=vec3(local.x+56.,local.y,h-9.)+t*vec3(dot(ray.xy,axis),dot(ray.xy,side),ray.z);
     vec2 uv=.5+vec2(-q.y,q.z)/(max(.1,q.x)*vec2(4.767014,2.383507));
     float edge=max(abs(uv.x-.5),abs(uv.y-.5));
     float fresnel=pow(1.-abs(dot(normalize(vViewPosition),normal)),4.);
     float pane=patchNoise(floor(vec2(angle*74.,h/4.504)));
     float weight=(1.-smoothstep(.41,.5,edge))*smoothstep(.1,4.,q.x);
     vec3 env=mix(vec3(.045,.068,.077),vec3(.49,.62,.73),smoothstep(-.09,.22,ray.z));
     if(hasPlaza&&radius<78.&&abs(angle)<.7)env=mix(env,texture2D(uPlaza,clamp(uv,.001,.999),.7).rgb,weight);
     float lobby=step(abs(local.y),16.7)*step(h,14.86);
     diffuseColor.rgb*=.39+.42*pane;
     totalEmissiveRadiance+=env*vec3(.76,.88,1.)*(.055+.052*pane+.13*lobby+.34*fresnel);
    }else if(vWall<17.5){
     vec2 tiles=vec2(local.y/1.1,local.x/.64);
     if(abs(normalWorld.z)<.5)tiles.y=h/.64;
     diffuseColor.rgb=stoneFinish(local,tiles,diffuseColor.rgb,0.);
     diffuseColor.rgb*=.42+.53*smoothstep(-67.8,-59.3,local.x);
     if(abs(normalWorld.z)<.5)diffuseColor.rgb*=.76;
     float foot=length(vec2(local.x+61.,min(abs(abs(local.y)-3.52),abs(abs(local.y)-9.34))));
     diffuseColor.rgb*=.51+.49*smoothstep(.49,1.32,foot);
    }else if(vWall<18.5){
     // Soft contact at the column feet and at the underside of the canopy.
     float gap=min(h-4.2784,12.32-h);
     if(abs(local.x+61.)<.6&&abs(local.y)<10.&&gap>=0.){
      float shade=.59+.41*smoothstep(.0,.62,gap);
      float grain=patchNoise(vSite.xy*16.+h*2.)-.5;
      diffuseColor.rgb*=vec3(.88,.95,1.06)*shade*(1.+.11*grain);
     }
    }else{
     float grass=patchNoise(local*.37)+.63*patchNoise(local*1.6)+.45*patchNoise(local*7.)-1.04;
     float blades=(patchNoise(local*53.)-.5)*(1.-smoothstep(.01,.06,length(fwidth(local))));
     diffuseColor.rgb*=vec3(.69,.75,.49)+vec3(.36,.26,.12)*grass+.63*blades;
     diffuseColor.rgb*=.72+.28*smoothstep(.0,.29,11.76-radius);
    }
   }else if(vWall>11.5&&vWall<12.5){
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
     float repair=patchNoise(q*.21)-.5;
     diffuseColor.rgb*=.96+.105*repair+.072*(patchNoise(q*1.3)-.5)+.54*(aggregate-.5)*(1.-smoothstep(4.,19.,rangeM));
   }else if(vWall>6.5&&vWall<7.5){
     vec2 q=vSite.xy;
     float rough=fract(sin(dot(floor(q*47.),vec2(10.31,26.27)))*495.);
     float grain=patchNoise(q*.28)+.48*patchNoise(q*.94)-.74;
     float variation=patchNoise(q*.066)-.5;
     diffuseColor.rgb*=vec3(.93,.94,.97)+vec3(.31,.19,.14)*variation+.17*grain+.44*(rough-.5)*(1.-smoothstep(12.,86.,length(vViewPosition)));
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
     vec3 water=mix(vec3(.047,.143,.121),vec3(.084,.149,.101),smoothstep(382.,496.,vSite.y));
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
  shader.fragmentShader=noiseGLSL+libraryGLSL+'uniform bool lakeMask;uniform sampler2D uBase; varying vec3 vSite;varying float vWall;\n'+shader.fragmentShader.replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nvec3 normalWorld=(vec4(normal,0.)*viewMatrix).xyz;\n'+extra)
  // Reserve the opaque target's alpha channel for lake pixels. A road
  // or floor at the same elevation must never acquire water reflections.
  shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`#include <opaque_fragment>
   if(lakeMask&&vWall>2.5&&vWall<3.5&&vSite.z<0.)gl_FragColor.a=0.;`)
 }
 return material
}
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
  s.vertexShader='attribute float kind;\n'+s.vertexShader.replace('#include <color_vertex>','#include <color_vertex>\nfloat treeTone=fract(sin(dot(instanceMatrix[3].xy,vec2(31.12,13.47)))*719.); if(kind>.5)vColor.rgb*=mix(vec3(.84,.91,.82),vec3(1.18,1.08,.92),treeTone); if(kind>.5&&length(instanceMatrix[3].xy)<61.)vColor.rgb*=vec3(.74,.71,.79);')
  s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nif(abs(vMapUv.x-.5)+abs(vMapUv.y-.5)>.001)normal=normalize(normal*.68+mat3(viewMatrix)*vec3(0.,0.,.91));')
 }
 return leaf
}

// While dragging, omit subpixel facade details on distant buildings only.
// Keep a separate index so picking and the final still use every triangle.
function distantIndex(g){
 const src=g.index.array,p=g.attributes.position.array
 const dst=new Uint32Array(src.length)
 let n=0
 for(let i=0;i<src.length;i+=3){
  const a=3*src[i],b=3*src[i+1],c=3*src[i+2]
  const x=p[b]-p[a],y=p[b+1]-p[a+1],z=p[b+2]-p[a+2]
  const u=p[c]-p[a],v=p[c+1]-p[a+1],w=p[c+2]-p[a+2]
  // Magnitude of the cross product is twice the area, in square metres.
  if((y*w-z*v)**2+(z*u-x*w)**2+(x*v-y*u)**2<.2**2)continue
  dst[n++]=src[i];dst[n++]=src[i+1];dst[n++]=src[i+2]
 }
 return new T.BufferAttribute(dst.slice(0,n),1)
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
 const libraryTypes=meta.colors.map((c,i)=>c==='a77869'?14:c==='22313e'||c==='304957'?16:c==='c4c0ba'?17:c==='dcded4'?18:types[i])
 const plazaTypes=meta.colors.map((c,i)=>['bc9583','c49a86','cbc7be','c39a83','89918e','c49881','c4c2b9','858d89','e4e1d8'].includes(c)?15:c==='74934b'?19:types[i])
 const hallTypes=meta.colors.map((c,i)=>['a86146','9f6149','ae6b50','a6654b'].includes(c)?20:c==='bf9582'?21:
  c==='25303a'?22:c==='777776'||c==='908b83'?23:c==='c4c0ba'?9:types[i])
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
   const surfaceTypes=name==='block/图书馆'?libraryTypes:name==='paths/文雍广场'?plazaTypes:
    name==='block/音乐厅'||name.startsWith('site/音乐厅')?hallTypes:types
   const index=new Uint32Array(f*3)
   colors=new Uint8Array(n*3);kind=new Uint8Array(n);posAttr=v.slice()
   for(let i=f-1;i>=0;i--){
    const c=faces[4*i+3],rgb=pal[c]
    for(let j=0;j<3;j++){
     const k=index[3*i+j]=faces[4*i+j];colors[3*k]=rgb[0];colors[3*k+1]=rgb[1];colors[3*k+2]=rgb[2]
     kind[k]=surfaceTypes[c]
    }
   }
   g.setIndex(new T.BufferAttribute(index,1))
  }
  const localZ=new Float32Array(posAttr.length/3),pad=grade.floors[name],threshold=grade.thresholds?.[name]
  const wings=grade.wings?.[name]
  const plaza=name==='paths/文雍广场'||name==='planting/广场树池'
  let wing=0
  const template=meta.instances[name]||name.startsWith('detail/')
  for(let i=0,k=0;i<localZ.length;i++,k+=3){
   const z=localZ[i]=posAttr[k+2]
   if(template)continue
   const base=threshold??siteLevel(posAttr[k],posAttr[k+1])
   if(plaza){posAttr[k+2]+=plazaBase(posAttr[k],posAttr[k+1],z,base);continue}
   if(wings){
    // Only the foot of the wall extends down to the terrain. Don't bend a
    // floor, or lift the paving under a passage, with the rest of the block.
    if(wing+1<wings.length&&i>=wings[wing+1][0])wing++
    const slab=wings[wing][1]
    posAttr[k+2]+=z<=.061?min(slab,base)-.2:slab
    continue
   }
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
   if(name.startsWith('block/')){
    g.computeBoundingBox()
    if(f>15000)obj.userData.distant=distantIndex(g)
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
    const atPlaza=z>1.9&&Math.hypot(x,y)<61
    const base=siteLevel(x,y)
    dummy.position.set(x,y,z+(atPlaza?plazaBase(x,y,z,base):base));dummy.rotation.z=a;dummy.scale.set(s,s,h);dummy.updateMatrix()
    groups.get(key).push(dummy.matrix.clone())
   }
   for(const ms of groups.values()){
    const o=new T.InstancedMesh(g,leaves,ms.length);ms.forEach((m,i)=>o.setMatrixAt(i,m))
    o.computeBoundingSphere();put(o);foliage.push({o,high,ms})
   }
  }
 }
 $('progress').value++
}

// All gestures move one point of interest and a camera orbiting it.
const focus=V(-64,75,0),pointers=new Map(),ray=new T.Raycaster()
let yaw=-23*deg,tilt=32*deg,range=1000
function viewBase(x,y){
 const base=siteLevel(x,y)
 // A low orbit should clear the plaza paving even over the lakeside skirt.
 const edge=clamp((hypot(x,y)-55.85)/4,0,1)
 return base+max(0,grade.floors['block/图书馆']+1.962-base)*(1-edge)
}
function orient(){
 forward.set(sin(yaw)*cos(tilt),cos(yaw)*cos(tilt),-sin(tilt))
 right.set(cos(yaw),-sin(yaw),0)
 vertical.crossVectors(right,forward)
 // Keep the requested pitch even for a close, almost level view.
 pos.copy(focus).addScaledVector(forward,-range)
 pos.z=max(pos.z,viewBase(pos.x,pos.y)+1.65)
 mat.makeBasis(right,vertical,forward.clone().negate())
 cam.quaternion.setFromRotationMatrix(mat)
 cam.updateMatrixWorld(true)
}
function screenRay(x,y){
 ray.setFromCamera({x:2*x/innerWidth-1,y:1-2*y/innerHeight},cam)
 return ray.ray
}
function onPlane(x,y,z){
 const line=screenRay(x,y)
 // Near the horizon keep pans finite, including those begun in the sky.
 const d=(pos.z-z)/max(.08,-line.direction.z)
 return line.at(clamp(d,0,range*4),V())
}
function pick(x,y){
 let hit=onPlane(x,y,focus.z)
 for(let j=0;j<3;j++)hit=onPlane(x,y,viewBase(hit.x,hit.y))
 // Anchor a zoom over a roof to the visible surface, not the earth behind it.
 const boxHit=V()
 for(const obj of stands){
  if(!obj.name.startsWith('block/')||!ray.ray.intersectBox(obj.geometry.boundingBox,boxHit))continue
  if(boxHit.distanceToSquared(pos)>hit.distanceToSquared(pos))continue
  const first=ray.intersectObject(obj,false)[0]
  if(first&&first.distance<pos.distanceTo(hit))hit.copy(first.point)
 }
 return hit
}
function update(){
 focus.x=clamp(focus.x,-1020,870)
 focus.y=clamp(focus.y,-920,1160)
 const base=viewBase(focus.x,focus.y)
 focus.z=clamp(focus.z,base,base+60)
 tilt=clamp(tilt,4*deg,PI/2)
 range=clamp(range,4,3700)
 orient()
 invalidate()
}
function pan(a,b){
 // Near the horizon the ray/ground intersection may be kilometres away.
 // Use a local screen scale for those drags instead of moving across campus.
 const scale=2*range/(cam.projectionMatrix.elements[5]*innerHeight)
 const delta=onPlane(...a,focus.z).sub(onPlane(...b,focus.z))
 const dx=b[0]-a[0],dy=b[1]-a[1]
 if(delta.length()>scale*4*hypot(dx,dy)||screenRay(...a).direction.z>-.12){
  delta.copy(right).multiplyScalar(-dx*scale)
  delta.addScaledVector(V(sin(yaw),cos(yaw),0),dy*scale/max(.32,sin(tilt)))
 }
 const above=focus.z-viewBase(focus.x,focus.y)
 focus.add(delta)
 focus.z=viewBase(focus.x,focus.y)+above*Math.exp(-delta.length()/42)
}
function zoom(point,factor){
 const next=clamp(range*factor,4,3700)
 // A wheel event over the sky has no ground point to zoom towards.
 if(screenRay(...point).direction.z<-.08){
  if(next<range)focus.lerp(pick(...point),1-next/range)
  else if(next>range){
   const anchor=onPlane(...point,focus.z)
   focus.lerp(anchor,1-next/range)
   const h=viewBase(focus.x,focus.y)
   focus.z=h+(focus.z-h)*range/next
  }
 }
 range=next
}
let settle=0
function gesture(){
 clearTimeout(settle)
 settle=setTimeout(()=>{settle=0;invalidate()},160)
 update()
}
function controls(){
 const xy=e=>[e.clientX,e.clientY]
 function pair(){
  const [[x,y],[u,v]]=pointers.values()
  return {mid:[(x+u)/2,(y+v)/2],length:max(10,hypot(u-x,v-y)),angle:atan2(v-y,u-x)}
 }
 let movingMap=false,start=null
 function release(e){
  if(!pointers.delete(e.pointerId))return
  start=null
  movingMap=false
 }
 function cancel(){
  pointers.clear()
  start=null
 }
 canvas.oncontextmenu=e=>e.preventDefault()
 canvas.onpointerdown=e=>{
  if(pointers.size===2)return
  e.preventDefault()
  if(!pointers.size)movingMap=e.button!==0||e.shiftKey||e.ctrlKey
  pointers.set(e.pointerId,xy(e))
  canvas.setPointerCapture(e.pointerId)
  if(pointers.size===2){
   const p=pair()
   const anchor=screenRay(...p.mid).direction.z<-.12?pick(...p.mid):focus.clone()
   start={...p,anchor,yaw,range,focus:focus.clone()}
  }
 }
 canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=release
 addEventListener('blur',cancel)
 addEventListener('resize',cancel)
 canvas.onpointermove=e=>{
  const a=pointers.get(e.pointerId)
  if(!a)return
  const b=xy(e)
  if(b[0]===a[0]&&b[1]===a[1])return
  pointers.set(e.pointerId,b)
  if(start){
   // Use one fixed reference for both contacts. Browsers report them
   // sequentially, so integrating each finger's motion introduces drift.
   const p=pair(),angle=start.angle-p.angle
   yaw=start.yaw+atan2(sin(angle),cos(angle))
   range=clamp(start.range*start.length/p.length,4,3700)
   const scale=range/start.range
   focus.copy(start.focus).lerp(start.anchor,1-scale)
   if(scale>1)focus.z=start.focus.z
   orient()
   const pivot=start.anchor.clone().sub(onPlane(...start.mid,start.anchor.z))
   if(screenRay(...start.mid).direction.z<-.12&&pivot.length()<2*range){
    pivot.z=0
    focus.add(pivot)
    orient()
   }
   pan(start.mid,p.mid)
  }else if(movingMap)pan(a,b)
  else{
   yaw-=(b[0]-a[0])*PI/clamp(innerWidth*.62,300,680)
   tilt+=(b[1]-a[1])*PI/clamp(innerHeight*1.55,520,1350)
  }
  gesture()
 }
 canvas.addEventListener('wheel',e=>{
  e.preventDefault()
  if(pointers.size)return
  const units=e.deltaMode===1?18:e.deltaMode===2?innerHeight:1
  if(e.shiftKey)tilt+=(e.deltaY||e.deltaX)*units*.003
  else if(!e.ctrlKey&&abs(e.deltaX)>abs(e.deltaY))yaw+=e.deltaX*units*.004
  else zoom(xy(e),Math.exp(clamp(e.deltaY*units*(e.ctrlKey ? .009 : .0019),-.65,.65)))
  gesture()
 },{passive:false})
}
function getShadow(){
 const k=clamp(range*.65,48,1060)
 const pt=focus.clone()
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
     vec4 surface=texture2D(colorTex,uv0);
     vec3 base=surface.rgb;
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
     gl_FragColor=vec4(surface.a<.5?reflection(base,z):base,1.);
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
 cam.near=clamp((altitude()-68)*.075,.12,45);cam.far=max(22000,pos.z*2.2+18000);cam.updateProjectionMatrix()
 scene.userData.sky.position.copy(pos);scene.userData.sky.scale.setScalar(cam.far*.87/36500)
 scene.fog.density=1/(1540+pos.z*2.9)
 const inCity=pos.z<4600
 for(const {high} of foliage)high.count=0
 for(const {o,high,ms} of foliage){
  const d=o.boundingSphere.center.distanceTo(pos)
  o.visible=pos.z<2000&&d<max(960,pos.z*3.8)
  if(!o.visible)continue
  if(d>o.boundingSphere.radius+158&&o.count===ms.length)continue
  o.count=0
  for(const m of ms){
   const e=m.elements
   const plaza=e[12]**2+e[13]**2<61**2
   const near=(pos.x-e[12])**2+(pos.y-e[13])**2+(pos.z-e[14])**2<(plaza?145**2:72**2)
   const target=near?high:o
   target.setMatrixAt(target.count++,m)
  }
  o.instanceMatrix.needsUpdate=true
  high.instanceMatrix.needsUpdate=true
 }
 for(const obj of stands)obj.visible=inCity
 for(const obj of closeups)obj.visible=obj.geometry.boundingSphere.distanceToPoint(pos)<82
 // Avoid regenerating the shadow map on every intermediate zoom step.
 const moving=settle!==0
 if(!moving||!scene.userData.last)getShadow()
 if(!moving&&!hasPlaza.value&&pos.distanceToSquared(libraryCentre)<200**2&&
    forward.dot(libraryCentre)>forward.dot(pos))capturePlaza()
 const coarse=[]
 if(moving&&!renderer.shadowMap.needsUpdate){
  const cutoff=canvas.height*cam.projectionMatrix.elements[5]*.32
  for(const obj of stands){
   const g=obj.geometry,idx=obj.userData.distant
   if(idx&&g.boundingSphere.distanceToPoint(pos)>cutoff){
    coarse.push([g,g.index])
    g.setIndex(idx)
   }
  }
 }
 lakeMask.value=altitude()<61&&canvas.width*canvas.height<5100000&&renderer.capabilities.maxSamples>=2
 try{
  if(lakeMask.value)streetPass()
  else renderer.render(scene,cam)
 }finally{
  for(const [g,index] of coarse)g.setIndex(index)
 }
}
async function boot(){
 setup()
 await Promise.all([groundMap(),loadTexture('land'),loadTexture('horizon')])
 await loadMesh('campus.gz',false)
 await loadMesh('region.gz',true)
 addGround()
 focus.z=siteLevel(focus.x,focus.y)
 range=max(640,575/cam.aspect)
 ready=true
 controls()
 update()
 $('#loading').remove()
}
boot().catch(e=>{console.error(e);$('#loading').textContent='地图加载失败，请使用支持 WebGL 2 的浏览器。'})
