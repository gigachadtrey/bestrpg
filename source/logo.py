"""Draws battle/title/logo.svg: the name in Cinzel (Open Font Licence) outlines over a long forked blade. usage: logo.py <cinzel-latin-700-normal.woff> <out.svg>"""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
f=TTFont(sys.argv[1]); gs=f.getGlyphSet(); cm=f.getBestCmap(); U=f['head'].unitsPerEm; x=40; d=[]
word='UNNAMED'; big={0:1.42}; k=172/U
for i,c in enumerate(word):
    g=gs[cm[ord(c)]]; s=k*big.get(i,1); p=SVGPathPen(gs,lambda v:f'{v:.1f}'.rstrip('0').rstrip('.')); base=182 if i else 206
    g.draw(TransformPen(p,(s,0,0,-s,x,base))); d.append(p.getCommands()); x+=g.width*s+(4 if i else 6)
    if word[i:i+2]in('LA','NA'): x-=16
W=x+40; print('width',W)
bl=f'M218 203 L{W-150:.0f} 200 L{W-36:.0f} 211.5 L{W-150:.0f} 208.5 L218 209.5Z M218 217 L{W-190:.0f} 214 L{W-70:.0f} 222 L{W-190:.0f} 221.5 L218 223.5Z'
hilt='M196 196 L220 199 L220 227 L196 230 L186 213Z M186 210.4 L140 211.4 L140 214.6 L186 215.6Z'
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} 250" role="img" aria-label="Unnamed"><defs>
<linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".48" stop-color="#eef3ff"/><stop offset=".52" stop-color="#b9c6ee"/><stop offset="1" stop-color="#f7ecff"/></linearGradient>
<linearGradient id="b" x1="0" x2="1"><stop offset="0" stop-color="#d9fffb"/><stop offset=".55" stop-color="#8fe6e4"/><stop offset="1" stop-color="#fff"/></linearGradient>
<filter id="s" x="-10%" y="-30%" width="120%" height="170%"><feDropShadow dx="0" dy="3" stdDeviation="2" flood-color="#0a0f33" flood-opacity=".75"/><feDropShadow dx="0" dy="0" stdDeviation="14" flood-color="#6f7cff" flood-opacity=".55"/></filter></defs>
<g filter="url(#s)"><path fill="url(#b)" d="{bl} {hilt}"/><circle cx="207" cy="213" r="6.5" fill="#17c6bd" stroke="#0b4a55" stroke-width="2"/><path fill="url(#a)" stroke="#1b2358" stroke-width="1.6" paint-order="stroke" d="{' '.join(d)}"/></g></svg>'''
open(sys.argv[2],'w').write(svg)
