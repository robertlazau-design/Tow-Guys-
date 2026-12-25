# Overpass (Highway Gothic's open cousin), stretched the way letters are painted on a road.
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
import sys
SY=2.15; WG=780
f=TTFont('overpass-latin-wght-normal.woff2')
print(f['fvar'].axes[0].minValue,f['fvar'].axes[0].maxValue,f['head'].unitsPerEm,f['OS/2'].sCapHeight,f['hhea'].ascent,f['hhea'].descent)
f=instancer.instantiateVariableFont(f,{'wght':WG})
o=subset.Options(); o.layout_features=['kern']; o.name_IDs=[0,1,2,3,4,5,6,13,14]; o.hinting=False; o.notdef_outline=True
s=subset.Subsetter(o); s.populate(text="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,-'’?!&()/:+"); s.subset(f)
gs=f.getGlyphSet(); new={}
for g in f.getGlyphOrder():
    r=DecomposingRecordingPen(gs); gs[g].draw(r); p=TTGlyphPen(None); r.replay(TransformPen(p,(1,0,0,SY,0,0))); new[g]=p.glyph()
for g,q in new.items(): f['glyf'][g]=q
cap=round(f['OS/2'].sCapHeight*SY)
# metrics hug the capitals, so line-height behaves: 1em box = cap height plus a little
asc,desc=cap+40,-40
h=f['hhea']; h.ascent,h.descent,h.lineGap=asc,desc,0; w=f['OS/2']; w.sTypoAscender,w.sTypoDescender,w.sTypoLineGap=asc,desc,0; w.usWinAscent,w.usWinDescent=asc,abs(desc)+260; w.sCapHeight=cap; w.fsSelection|=1<<7
for n in f['name'].names:
    if n.nameID in (1,4,16): n.string='Tow Guys Pavement'
    if n.nameID==6: n.string='TowGuysPavement'
    if n.nameID==3: n.string='TowGuysPavement;from Overpass'
for t in ('HVAR','MVAR','STAT','gasp','prep','fpgm','cvt '): 
    if t in f: del f[t]
f.save('pavement.ttf'); f.flavor='woff2'; f.save('pavement.woff2')
import os; print('cap',cap,os.path.getsize('pavement.woff2'))
