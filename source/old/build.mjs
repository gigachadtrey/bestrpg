// Makes battle/old.js: the whole game in one file for old computers and browsers (WebGL 1, no import maps, older JavaScript). index.html loads it instead of game.js when needed.
// Uses three r162, the last one that can draw with WebGL 1. Run after every change to the code in battle/, before offline.py:
//   npm i esbuild three@0.162.0 fflate@0.8.2   (anywhere; MODULES is that folder's node_modules)
//   MODULES=/path/node_modules node source/old/build.mjs
import{createRequire}from'module';import fs from'fs';import path from'path';import{fileURLToPath}from'url';
const M=process.env.MODULES,here=path.dirname(fileURLToPath(import.meta.url)),out=path.join(here,'../../battle/old.js'),{build}=createRequire(M+'/')('esbuild');
const swap=(s,a,b)=>{if(s.split(a).length!==2)throw Error('three changed: '+a.slice(0,60));return s.replace(a,()=>b)};
const cpuSkin=`const skins_ = new WeakMap(), skA_ = new Matrix4(), skB_ = new Matrix4();
function cpuSkin( o, frame, seen ) {
	const src = o.geometry, sk = o.skeleton, A = src.attributes; let k = skins_.get( o );
	if ( k === undefined || k.src !== src ) {
		const n = A.position.count, I = new Uint16Array( n * 4 ), W = new Float32Array( n * 4 ), g = new BufferGeometry();
		for ( let i = 0; i < n; i ++ ) { let t = 0; for ( let j = 0; j < 4; j ++ ) { I[ 4 * i + j ] = 12 * A.skinIndex.getComponent( i, j ); t += W[ 4 * i + j ] = A.skinWeight.getComponent( i, j ); } if ( t > 0 ) for ( let j = 0; j < 4; j ++ ) W[ 4 * i + j ] /= t; }
		const mk = () => { const a = new BufferAttribute( new Float32Array( n * 3 ), 3 ); a.usage = DynamicDrawUsage; return a; };
		g.setAttribute( 'skP', mk() ); g.setAttribute( 'skN', mk() ); g.groups = src.groups;
		skins_.set( o, k = { src, g, I, W, n, m: new Float32Array( sk.bones.length * 12 ), f: - 1, fresh: true } );
	}
	const g = k.g; if ( k.f === frame ) return g; k.f = frame;
	if ( seen.get( sk ) !== frame ) { sk.update(); seen.set( sk, frame ); }
	if ( g.index !== src.index ) g.setIndex( src.index ); g.drawRange = src.drawRange;
	for ( const q in A ) if ( q !== 'skinIndex' && q !== 'skinWeight' && g.attributes[ q ] !== A[ q ] ) g.setAttribute( q, A[ q ] );
	const M = k.m, nb = sk.bones.length; let moved = k.fresh; k.fresh = false;
	for ( let b = 0; b < nb; b ++ ) {
		const e = skA_.multiplyMatrices( o.bindMatrixInverse, skB_.fromArray( sk.boneMatrices, b * 16 ) ).multiply( o.bindMatrix ).elements;
		for ( let r = 0; r < 3; r ++ ) for ( let c = 0; c < 4; c ++ ) { const at = b * 12 + r * 4 + c, x = e[ c * 4 + r ]; if ( Math.abs( M[ at ] - x ) > 2e-5 ) moved = true; }
		if ( moved ) break;
	}
	if ( ! moved ) return g;
	for ( let b = 0; b < nb; b ++ ) { const e = skA_.multiplyMatrices( o.bindMatrixInverse, skB_.fromArray( sk.boneMatrices, b * 16 ) ).multiply( o.bindMatrix ).elements; for ( let r = 0; r < 3; r ++ ) for ( let c = 0; c < 4; c ++ ) M[ b * 12 + r * 4 + c ] = e[ c * 4 + r ]; }
	const P = A.position.array, N = A.normal.array, I = k.I, W = k.W, op = g.attributes.skP.array, on = g.attributes.skN.array;
	for ( let i = 0, n = k.n; i < n; i ++ ) {
		const q = 4 * i, p = 3 * i; let a0 = 0, a1 = 0, a2 = 0, a3 = 0, b0 = 0, b1 = 0, b2 = 0, b3 = 0, c0 = 0, c1 = 0, c2 = 0, c3 = 0;
		for ( let j = 0; j < 4; j ++ ) { const w = W[ q + j ]; if ( w === 0 ) continue; const m = I[ q + j ]; a0 += w * M[ m ]; a1 += w * M[ m + 1 ]; a2 += w * M[ m + 2 ]; a3 += w * M[ m + 3 ]; b0 += w * M[ m + 4 ]; b1 += w * M[ m + 5 ]; b2 += w * M[ m + 6 ]; b3 += w * M[ m + 7 ]; c0 += w * M[ m + 8 ]; c1 += w * M[ m + 9 ]; c2 += w * M[ m + 10 ]; c3 += w * M[ m + 11 ]; }
		const x = P[ p ], y = P[ p + 1 ], z = P[ p + 2 ], u = N[ p ], v = N[ p + 1 ], t = N[ p + 2 ];
		op[ p ] = a0 * x + a1 * y + a2 * z + a3; op[ p + 1 ] = b0 * x + b1 * y + b2 * z + b3; op[ p + 2 ] = c0 * x + c1 * y + c2 * z + c3;
		on[ p ] = a0 * u + a1 * v + a2 * t; on[ p + 1 ] = b0 * u + b1 * v + b2 * t; on[ p + 2 ] = c0 * u + c1 * v + c2 * t;
	}
	g.attributes.skP.needsUpdate = true; g.attributes.skN.needsUpdate = true; return g;
}
`;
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

 // Chips from around 2009 read the bone texture wrong and bodies come out stretched. There (window.SKIN_CPU, set in index.html) the processor moves the skin: cpuSkin() gives every body its own finished skP/skN, the chip only draws them
 s=swap(s,"\t\t\t'\tattribute vec4 skinIndex;',\n\t\t\t'\tattribute vec4 skinWeight;',","\t\t\twindow.SKIN_CPU ? '#define SKIN_CPU\\nattribute vec3 skP;attribute vec3 skN;' : 'attribute vec4 skinIndex;attribute vec4 skinWeight;',");
 const chunk=(name,cpu)=>{const h='var '+name+' = "#ifdef USE_SKINNING\\n',i=s.indexOf(h),e=s.indexOf('\\n#endif";',i);if(i<0||e<0||s.indexOf(h,i+1)>=0)throw Error('three changed: '+name);const b=s.slice(i+h.length,e);s=s.slice(0,i)+h+'#ifdef SKIN_CPU\\n'+cpu+'\\n#else\\n'+b+'\\n#endif'+s.slice(e)};
 chunk('skinbase_vertex','');chunk('skinning_pars_vertex','');chunk('skinnormal_vertex','objectNormal = skN;');chunk('skinning_vertex','transformed = skP + skN * dot( transformed - position, normal );');
 s=swap(s,"\t\tconst geometry = object.geometry;\n\t\tconst buffergeometry = geometries.get( object, geometry );\n\n\t\t// Update once","\t\tconst geometry = object.isSkinnedMesh && window.SKIN_CPU ? cpuSkin( object, frame, updateMap ) : object.geometry;\n\t\tconst buffergeometry = geometries.get( object, geometry );\n\n\t\t// Update once");
 s=swap(s,"function WebGLObjects( gl, geometries, attributes, info ) {",cpuSkin+"\nfunction WebGLObjects( gl, geometries, attributes, info ) {");
 return s};
const r=await build({entryPoints:[path.join(here,'entry.js')],bundle:true,minify:true,format:'iife',target:['es2017'],outfile:out,legalComments:'none',metafile:true,banner:{js:'/* Made by source/old/build.mjs. three.js r162 and fflate are under the MIT license, see lib/three-license.txt */'},
 plugins:[{name:'mods',setup(b){b.onResolve({filter:/^three$/},()=>({path:M+'/three/build/three.module.js'}));b.onResolve({filter:/^three\/addons\//},a=>({path:M+'/three/examples/jsm/'+a.path.slice(13)}));b.onResolve({filter:/^fflate$/},()=>({path:M+'/fflate/esm/browser.js'}));b.onLoad({filter:/three\.module\.js$/},()=>({contents:three(),loader:'js'}))}}]});
console.log('old.js',(fs.statSync(out).size/1e6).toFixed(2)+' MB',r.warnings.length,'warnings')
