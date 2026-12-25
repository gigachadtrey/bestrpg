// Makes battle/old.js: the whole game in one file for old computers and browsers (WebGL 1, no import maps, older JavaScript). index.html loads it instead of game.js when needed.
// Uses three r162, the last one that can draw with WebGL 1. Run after every change to the code in battle/, before offline.py:
//   npm i esbuild three@0.162.0 fflate@0.8.2   (anywhere; MODULES is that folder's node_modules)
//   MODULES=/path/node_modules node source/old/build.mjs
import{createRequire}from'module';import fs from'fs';import path from'path';import{fileURLToPath}from'url';
const M=process.env.MODULES,here=path.dirname(fileURLToPath(import.meta.url)),out=path.join(here,'../../battle/old.js'),{build}=createRequire(M+'/')('esbuild');
const swap=(s,a,b)=>{if(s.split(a).length!==2)throw Error('three changed: '+a.slice(0,60));return s.replace(a,()=>b)};
const three=()=>{let s=fs.readFileSync(M+'/three/build/three.module.js','utf8');
 // WebGL 1 can't shrink sRGB pictures, so they would shimmer. They stay as they are and the shader does the sum
 s=swap(s,"if ( isWebGL2 === false ) {\n\n\t\t\t\t\t// in WebGL 1, try to use EXT_sRGB","if ( isWebGL2 === false ) { return image;\n\n\t\t\t\t\t// in WebGL 1, try to use EXT_sRGB");
 s=swap(s,"decodeVideoTexture: HAS_MAP && ( material.map.isVideoTexture === true ) &&","decodeVideoTexture: HAS_MAP && ( material.map.isVideoTexture === true || IS_WEBGL2 === false ) &&");
 const dec="mix( pow( X.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), X.rgb * 0.0773993808, vec3( lessThanEqual( X.rgb, vec3( 0.04045 ) ) ) )".replace(/X/g,'pT');
 s=swap(s,"#ifdef USE_MAP\\n\\tdiffuseColor *= texture2D( map, uv );","#ifdef USE_MAP\\n\\tvec4 pT = texture2D( map, uv );\\n\\t#ifdef DECODE_VIDEO_TEXTURE\\n\\tpT.rgb = "+dec+";\\n\\t#endif\\n\\tdiffuseColor *= pT;");
 // people have bones, and r162 only reads them the WebGL 2 way
 s=swap(s,"tuniform highp sampler2D boneTexture;\\n\\tmat4 getBoneMatrix( const in float i ) {\\n","tuniform highp sampler2D boneTexture;\\n\\t#if __VERSION__ < 300\\n\\tuniform float boneTextureSize;\\n\\tvec4 bT(float x,float y){return texture2D(boneTexture,vec2(x+.5,y+.5)/boneTextureSize);}\\n\\tmat4 getBoneMatrix(const in float i){float j=floor(i+.5)*4.,x=mod(j,boneTextureSize),y=floor(j/boneTextureSize);return mat4(bT(x,y),bT(x+1.,y),bT(x+2.,y),bT(x+3.,y));}\\n\\t#else\\n\\tmat4 getBoneMatrix( const in float i ) {\\n");
 s=swap(s,"boneTexture, ivec2( x + 3, y ), 0 );\\n\\t\\treturn mat4( v1, v2, v3, v4 );\\n\\t}\\n#endif","boneTexture, ivec2( x + 3, y ), 0 );\\n\\t\\treturn mat4( v1, v2, v3, v4 );\\n\\t}\\n\\t#endif\\n#endif");
 s=swap(s,"p_uniforms.setValue( _gl, 'boneTexture', skeleton.boneTexture, textures );","p_uniforms.setValue( _gl, 'boneTexture', skeleton.boneTexture, textures ); if ( capabilities.isWebGL2 === false ) p_uniforms.setValue( _gl, 'boneTextureSize', skeleton.boneTexture.image.width );");
 return s};
const r=await build({entryPoints:[path.join(here,'entry.js')],bundle:true,minify:true,format:'iife',target:['es2017'],outfile:out,legalComments:'none',metafile:true,banner:{js:'/* Made by source/old/build.mjs. three.js r162 and fflate are under the MIT license, see lib/three-license.txt */'},
 plugins:[{name:'mods',setup(b){b.onResolve({filter:/^three$/},()=>({path:M+'/three/build/three.module.js'}));b.onResolve({filter:/^three\/addons\//},a=>({path:M+'/three/examples/jsm/'+a.path.slice(13)}));b.onResolve({filter:/^fflate$/},()=>({path:M+'/fflate/esm/browser.js'}));b.onLoad({filter:/three\.module\.js$/},()=>({contents:three(),loader:'js'}))}}]});
console.log('old.js',(fs.statSync(out).size/1e6).toFixed(2)+' MB',r.warnings.length,'warnings')
