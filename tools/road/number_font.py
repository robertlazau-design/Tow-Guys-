# The phone number's lettering: Barlow Semi Condensed Bold (open license, in public/fonts), cut down to
# digits, brackets and a dash, and scaled so font-size equals the height of a digit.
# Needs the npm package @fontsource/barlow-semi-condensed installed in this folder.
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.boundsPen import BoundsPen

f = TTFont('node_modules/@fontsource/barlow-semi-condensed/files/barlow-semi-condensed-latin-700-normal.woff2')
o = subset.Options(); o.layout_features = []; o.hinting = False; o.notdef_outline = True; o.name_IDs = ['*']
s = subset.Subsetter(o); s.populate(text='0123456789()- H'); s.subset(f)
gs = f.getGlyphSet(); bp = BoundsPen(gs); gs[f.getBestCmap()[ord('H')]].draw(bp); k = 1000 / bp.bounds[3]
new = {}
for g in f.getGlyphOrder():
    r = DecomposingRecordingPen(gs); gs[g].draw(r); p = TTGlyphPen(None); r.replay(TransformPen(p, (k, 0, 0, k, 0, 0))); new[g] = p.glyph()
for g, q in new.items(): f['glyf'][g] = q
for g, (a, l) in list(f['hmtx'].metrics.items()): f['hmtx'][g] = (round(a * k), round(l * k))
f['head'].unitsPerEm = 1000
h = f['hhea']; h.ascent, h.descent, h.lineGap = 1000, 0, 0
w = f['OS/2']; w.sTypoAscender, w.sTypoDescender, w.sTypoLineGap = 1000, 0, 0; w.usWinAscent, w.usWinDescent = 1100, 300; w.fsSelection |= 1 << 7
for n in f['name'].names:
    if n.nameID in (1, 4, 16): n.string = 'Tow Guys Number'
    elif n.nameID == 6: n.string = 'TowGuysNumber'
for t in ('gasp', 'prep', 'fpgm', 'cvt ', 'GSUB', 'GPOS', 'GDEF'):
    if t in f: del f[t]
f.flavor = 'woff2'; f.save('../../public/fonts/towguys-number.woff2')
cm = f.getBestCmap()
for row in ('(971) 222-7994', '971-222-7994'): print(row, 'is', round(sum(f['hmtx'][cm[ord(c)]][0] for c in row) / 1000, 3), 'digit heights wide (--w in road.css, .foot-number in index.css)')
