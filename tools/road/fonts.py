# The road's lettering: Alumni Sans cut down to capitals and numbers, stretched like letters painted on
# a road, and scaled so font-size equals the height of a capital (100px type is 100px tall).
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.cu2quPen import Cu2QuPen
import json,os
os.makedirs('out',exist_ok=True)
V='node_modules/@fontsource-variable/'
ALUMNI=(V+'alumni-sans/files/alumni-sans-latin-wght-normal.woff2',{'wght':900},1.32,8)
# Spanish letters are their own small files: a page only fetches them when it uses one (unicode-range in road.css and index.css).
ES='ÁÉÍÓÚÜÑ¿¡'
SET={'block':(*ALUMNI,"ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .,-'’?!&()/:+",'towguys'),'spanish':(*ALUMNI,ES,'towguys-es')}
W={}
for name,(src,axes,sy,track,text,file) in SET.items():
    f=TTFont(src); loc={a.axisTag:axes.get(a.axisTag,a.defaultValue) for a in f['fvar'].axes}; f=instancer.instantiateVariableFont(f,loc)
    from fontTools.pens.boundsPen import BoundsPen
    gs=f.getGlyphSet(); bp=BoundsPen(gs); gs[f.getBestCmap()[ord('H')]].draw(bp); cap=bp.bounds[3]
    o=subset.Options(); o.layout_features=['kern']; o.name_IDs=['*']; o.hinting=False; o.notdef_outline=True
    s=subset.Subsetter(o); s.populate(text=text); s.subset(f)
    gs=f.getGlyphSet()
    U=1000; ky=U/cap; kx=ky/sy; new={}
    for g in f.getGlyphOrder():
        r=DecomposingRecordingPen(gs); gs[g].draw(r); p=TTGlyphPen(None); up=0
        if g in ('exclamdown','questiondown'): bp=BoundsPen(gs); gs[g].draw(bp); up=-bp.bounds[1]*ky-20  # ¡ and ¿ hang low for small letters; stand them beside capitals
        r.replay(TransformPen(p,(kx,0,0,ky,track/2,up))); new[g]=p.glyph()
    for g,q in new.items(): f['glyf'][g]=q
    for g,(a,l) in list(f['hmtx'].metrics.items()): f['hmtx'][g]=(round(a*kx)+track,round(l*kx))
    if 'GPOS' in f:
        for lk in f['GPOS'].table.LookupList.Lookup:
            for st in lk.SubTable:
                st=getattr(st,'ExtSubTable',st)
                def sc(v):
                    if v is not None and getattr(v,'XAdvance',None): v.XAdvance=round(v.XAdvance*kx)
                if st.LookupType!=2: continue
                if st.Format==1:
                    for ps in st.PairSet:
                        for r in ps.PairValueRecord: sc(r.Value1); sc(r.Value2)
                else:
                    for c1 in st.Class1Record:
                        for c2 in c1.Class2Record: sc(c2.Value1); sc(c2.Value2)
    f['head'].unitsPerEm=U; h=f['hhea']; h.ascent,h.descent,h.lineGap=U,0,0; w=f['OS/2']; w.sTypoAscender,w.sTypoDescender,w.sTypoLineGap=U,0,0; w.usWinAscent,w.usWinDescent=U+60,240; w.sCapHeight=U; w.sxHeight=U; w.fsSelection|=1<<7
    fam='Tow Guys'
    for n in f['name'].names:
        if n.nameID in (1,4,16): n.string=fam
        elif n.nameID==6: n.string=fam.replace(' ','')
        elif n.nameID==3: n.string=fam+';modified'
    for t in ('HVAR','MVAR','STAT','gasp','prep','fpgm','cvt ','GSUB','GDEF'):
        if t in f: del f[t]
    f.save(f'out/{name}.ttf'); f.flavor='woff2'; p=f'../../public/fonts/{file}.woff2'; f.save(p)
    cm=f.getBestCmap(); W[name]={chr(k):round(f['hmtx'][g][0]/U,3) for k,g in cm.items()}
    e=lambda t: round(sum(W['block'][c] for c in t),2); print(name,os.path.getsize(p),{t:e(t) for t in ('971','7994','222-7994','971-222-7994','PRIVATE PROPERTY IMPOUND','WOOD VILLAGE')})
open('../../src/road/letters.ts','w').write('''// How wide each painted letter is, in capital heights (made by tools/road/fonts.py).
// Lets a line fill its lane exactly, in the HTML, before any script runs.
const EM: Record<string, number> = '''+json.dumps({**W['block'],**W['spanish']},ensure_ascii=False)+''';

export const ems = (line: string) =>
  Number([...line.toUpperCase()].reduce((n, ch) => n + (EM[ch] ?? 0.45), 0).toFixed(3));
''')

# The reading font's Spanish letters, cut from the same Schibsted Grotesk (é is already in the main file).
f=TTFont(V+'schibsted-grotesk/files/schibsted-grotesk-latin-wght-normal.woff2')
o=subset.Options(); o.layout_features=['kern','mark','mkmk','ccmp']; o.name_IDs=['*']; o.hinting=False
s=subset.Subsetter(o); s.populate(text='áíóúüñ'+ES); s.subset(f)
f.flavor='woff2'; p='../../public/fonts/schibsted-grotesk-es.woff2'; f.save(p); print('schibsted-grotesk-es',os.path.getsize(p))
