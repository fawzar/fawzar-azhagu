from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph,GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.misc.roundTools import otRound
from fontTools.pens.ttGlyphPen import TTGlyphPen
from array import array
import math
def stylize(f,strength=1.15):
 gtab=f['glyf'];originals={}
 for name in f.getGlyphOrder():
  g=gtab[name]
  if g.numberOfContours:
   coords,ends,flags=g.getCoordinates(gtab);originals[name]=(list(coords),list(ends),list(flags))
 for name,(coords,ends,flags) in originals.items():
  # Individual, authored contour revisions to the concept's prominent letters.
  edits={
   'ta-tamil':{0:(14,-354),1:(16,-289),2:(18,-220),3:(62,-180),4:(104,-128),5:(178,-96),6:(245,-81),7:(282,-79),43:(155,-176),44:(62,-268)},
   'llla-tamil':{22:(902,-83),23:(850,-202),41:(415,-135),42:(352,-192)},
   'a-tamil':{0:(1082,-260),47:(1285,-202)},
   'ku-tamil':{8:(232,530),9:(258,468)}
  }
  for i,p in edits.get(name,{}).items():coords[i]=p
  pts=[];newflags=[];newends=[];start=0
  tamil='tamil' in name.lower()
  # detached marks and tiny counters need extra protection
  mark=f['hmtx'][name][0]==0 or any(x in name for x in ('Matra','mark','anusvara','halant'))
  for end in ends:
   cp=coords[start:end+1];n=len(cp);fl=[flags[start+i]&1 for i in range(n)]
   area=sum(cp[j-1][0]*cp[j][1]-cp[j][0]*cp[j-1][1] for j in range(n))/2
   orig=cp[:];sized=[]
   w=max(p[0] for p in cp)-min(p[0] for p in cp);h=max(p[1] for p in cp)-min(p[1] for p in cp)
   for i,(x,y) in enumerate(cp):
    prev=cp[(i-1)%n];nxt=cp[(i+1)%n]
    dx=x-prev[0];dy=y-prev[1];ddx=nxt[0]-x;ddy=nxt[1]-y
    a=math.hypot(dx,dy);b=math.hypot(ddx,ddy)
    if a>0 and b>0:tx=dx/a+ddx/b;ty=dy/a+ddy/b
    else:tx=nxt[0]-prev[0];ty=nxt[1]-prev[1]
    L=math.hypot(tx,ty);nx,ny=(-ty/L,tx/L) if L else (0,0)
    # heavier verticals, delicate horizontal strokes; protect narrow counters
    protect=0.55 if min(w,h)<150 or mark else 1.
    if area>0:protect*=0.78
    frac=max(0,min(1,y/600))
    outx=(21+10*(1-frac))*strength*protect
    outy=(9+8*(1-frac))*strength*protect
    ox=x+nx*outx;oy=y+ny*outy
    # gentle variable-width bow flowing into ornamental terminals
    x2=ox*0.98+0.026*oy; y2=oy
    sized.append((x2,y2))
   for i,(xx,yy) in enumerate(sized):
    x,y=orig[i];j=(i+1)%n;nx0,ny0=orig[j]
    # Hand-built quadratic caps in place of exterior flat tops of the Tamil body.
    # Keep the stem structure/counter unchanged. The point is a decorative extension.
    if tamil and not mark and area<0 and fl[i] and fl[j] and 550<=y<=575 and abs(y-ny0)<=2 and nx0-x>=115:
     span=nx0-x;ex,ey=sized[j]
     if span<=245:
      # Broad stem top: curved approach and a fine crest.
      pts.extend([(otRound(xx),otRound(yy-30)),(otRound(xx-4),otRound(yy+43)),(otRound(ex+37),otRound(ey+42)),(otRound(ex+8),otRound(ey+6))]);newflags.extend([1,0,1,0])
     else:
      # Long crossbar: lift slightly, then sweep into a sharpened tip.
      pts.extend([(otRound(xx),otRound(yy)),(otRound(xx+0.64*(ex-xx)),otRound(yy-20)),(otRound(ex+42),otRound(ey+65)),(otRound(ex+10),otRound(ey+9))]);newflags.extend([1,0,1,0])
    else:
     pts.append((otRound(xx),otRound(yy)));newflags.append(fl[i])
   newends.append(len(pts)-1);start=end+1
  g=Glyph();g.numberOfContours=len(newends);g.coordinates=GlyphCoordinates(pts);g.endPtsOfContours=newends;g.flags=array('B',newflags);g.program=Program();g.program.fromBytecode([])
  gtab[name]=g
 # custom pointed pulli, centered on the original anchor position
 pen=TTGlyphPen(None);pen.moveTo((0,843));pen.qCurveTo((86,768),(87,726));pen.qCurveTo((87,645),(0,645));pen.qCurveTo((-87,645),(-87,726));pen.qCurveTo((-86,768),(0,843));pen.closePath();gtab['halant-tamil']=pen.glyph()
 for name in f.getGlyphOrder():
  g=gtab[name];g.recalcBounds(gtab)
  adv,lsb=f['hmtx'][name];f['hmtx'][name]=(max(0,otRound(adv*.98)+(13 if adv>0 else 0)),getattr(g,'xMin',otRound(lsb*.98)))
 for tag in ['fpgm','prep','cvt ','DSIG']:
  if tag in f:del f[tag]
 seen=set()
 def walk(x):
  if id(x) in seen:return
  seen.add(id(x))
  if isinstance(x,(list,tuple)):
   for v in x:walk(v)
  elif hasattr(x,'__dict__'):
   if x.__class__.__name__=='Anchor':
    x.XCoordinate=otRound(.98*x.XCoordinate+.026*x.YCoordinate)
   for a in ['XPlacement','XAdvance']:
    if hasattr(x,a) and getattr(x,a) is not None:setattr(x,a,otRound(.98*getattr(x,a)+(.026*getattr(x,'YPlacement',0) if a=='XPlacement' else 0)))
   for v in vars(x).values():walk(v)
 for tag in ['GPOS','GDEF']:
  if tag in f:walk(f[tag].table)
 return f
# Active development sources are the original OFL binaries plus the authored
# contour edits in this script. The export script also produces full TTX XML
# and editable UFO outlines.
from pathlib import Path
import tempfile
from fontTools import subset
from fontTools.merge import Merger
from fontTools.ttLib import newTable
from fontTools.ttLib.tables import ttProgram
ROOT=Path(__file__).resolve().parents[1]
FAMILY='Fawzar Azhagu'
PS='FawzarAzhagu-Bold'
VERSION='1.000'
REPO='https://github.com/fawzar/fawzar-azhagu'
COPYRIGHT=('Copyright 2026 The Fawzar Azhagu Project Authors ('+REPO+'), '
           'Copyright 2017 Google Inc. (Noto Serif Tamil), Copyright 2015 Google LLC (Noto Serif)')

def add_base(font,st,glyph,ref):
    # Copy ref's base anchors in one MarkBasePos subtable to glyph, centred on its advance.
    import copy
    bases=st.BaseCoverage.glyphs
    if glyph in bases or ref not in bases: return False
    hmtx=font['hmtx']
    rec=copy.deepcopy(st.BaseArray.BaseRecord[bases.index(ref)])
    dx=(hmtx[glyph][0]-hmtx[ref][0])//2
    for a in rec.BaseAnchor:
        if a is None: continue
        a.XCoordinate+=dx
        if getattr(a,'Format',1)==2: a.Format=1; del a.AnchorPoint
    pairs=sorted(zip(bases+[glyph],st.BaseArray.BaseRecord+[rec]),key=lambda p:font.getGlyphID(p[0]))
    st.BaseCoverage.glyphs=[p[0] for p in pairs]
    st.BaseArray.BaseRecord=[p[1] for p in pairs]; st.BaseArray.BaseCount=len(pairs)
    return True

def mark_subtables(font):
    if 'GPOS' not in font: return []
    subs=[]
    for lk in font['GPOS'].table.LookupList.Lookup:
        for st in lk.SubTable:
            # Noto Serif wraps its lookups in extension subtables (type 9).
            if lk.LookupType==9: st=st.ExtSubTable
            if st.LookupType==4: subs.append(st)
    return subs

def attach_dotted_circle(font):
    # Give the dotted circle (U+25CC) base anchors in every mark lookup that lacks
    # them, so a combining mark typed on its own is drawn over the circle.
    cmap=font.getBestCmap(); dc=cmap.get(0x25CC)
    if not dc: return
    for st in mark_subtables(font):
        bases=st.BaseCoverage.glyphs
        ref=next((g for g in (cmap.get(0x6F),'ka-tamil') if g in bases),bases[0])
        add_base(font,st,dc,ref)

# Letters without their own accent positions borrow them from the closest basic
# letter, so that for example ɔ̃ and ɛ́ (used in many African languages) stack correctly.
LOOKALIKE={'ɔ':'o','ɛ':'e','ɓ':'b','ə':'e','ǝ':'e','ɗ':'d','ɖ':'d','ɩ':'ı','ɨ':'ı','ʋ':'v','ɣ':'y',
    'ʉ':'u','ʊ':'u','ɲ':'n','ŋ':'n','ƴ':'y','ƙ':'k','ɑ':'o','ɐ':'o','ɒ':'o','ʌ':'v','ɜ':'e','ɘ':'e',
    'ɤ':'y','ɯ':'u','ɪ':'ı','ʏ':'y','ʃ':'f','ʒ':'z','ɸ':'o','ð':'o','ƌ':'d','ƒ':'f','ɠ':'g','ɦ':'h',
    'Ɛ':'E','Ɔ':'O','Ə':'E','Ǝ':'E','Ɓ':'B','Ɗ':'D','Ɖ':'D','Ɩ':'I','Ɨ':'I','Ʋ':'V','Ɣ':'Y','Ʊ':'U',
    'Ɲ':'N','Ŋ':'N','Ƴ':'Y','Ƙ':'K','Ʌ':'V','Ɑ':'O','Ʃ':'E','Ʒ':'Z','Ɤ':'Y','Ɯ':'M','Ꞌ':'I','ꞌ':'ı'}

def add_capital_ramshorn(font):
    # U+A7CB Ɤ (Dan, Goo) is not in the upstream Noto Sans; make it from ɤ (U+0264)
    # enlarged to capital height, keeping stems close to their original weight.
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.transformPen import TransformPen
    cmap=font.getBestCmap()
    if 0xA7CB in cmap or 0x264 not in cmap: return
    src=cmap[0x264]; gs=font.getGlyphSet()
    xh=font['OS/2'].sxHeight or 536; ch=font['OS/2'].sCapHeight or 714
    sy=ch/xh; sx=1+(sy-1)*0.45
    pen=TTGlyphPen(gs); gs[src].draw(TransformPen(pen,(sx,0,0,sy,0,0)))
    name='uniA7CB'
    font.setGlyphOrder(font.getGlyphOrder()+[name])
    font['glyf'][name]=pen.glyph()
    adv,lsb=font['hmtx'][src]
    font['hmtx'][name]=(round(adv*sx),round(lsb*sx))
    for t in font['cmap'].tables:
        if t.isUnicode(): t.cmap[0xA7CB]=name

def attach_latin_bases(font):
    import unicodedata
    cmap=font.getBestCmap()
    subs=[st for st in mark_subtables(font) if cmap.get(0x6F) in st.BaseCoverage.glyphs or cmap.get(0x4F) in st.BaseCoverage.glyphs]
    added=0
    for cp,g in sorted(cmap.items()):
        if not (0x80<=cp<0x2D00 or 0xA720<=cp<0xAB70): continue
        ch=chr(cp)
        # Letters newer than Python's Unicode data are matched through LOOKALIKE.
        if ch not in LOOKALIKE and (not unicodedata.category(ch).startswith('L') or unicodedata.decomposition(ch)): continue
        ref=LOOKALIKE.get(ch)
        if ref is None:
            ref='O' if ch.isupper() else 'o'
        refg=cmap.get(ord(ref))
        for st in subs:
            if refg and add_base(font,st,g,refg): added+=1
    return added


def add_rendering_tables(f):
    # Unhinted: smooth rendering at every size, with smart dropout control.
    gasp=newTable('gasp');gasp.version=1;gasp.gaspRange={0xFFFF:0x000F};f['gasp']=gasp
    prep=newTable('prep');prep.program=ttProgram.Program()
    prep.program.fromAssembly(['PUSHW[ ]','511','SCANCTRL[ ]','PUSHB[ ]','4','SCANTYPE[ ]']);f['prep']=prep
def build():
    base=ROOT/'sources/base';a=TTFont(base/'NotoSerifTamil-Bold.ttf');b=TTFont(base/'NotoSerif-Bold.ttf')
    wanted=set(range(0x20,0x0250))|set(range(0x1e00,0x1f00))|set(range(0x2000,0x2070))|set(range(0x20a0,0x20c0))|set(range(0x2100,0x2150))|set(range(0x300,0x370))|{0x2212,0x2215,0x25cc,0x2713,0xfeff,0xfffd}
    # Lowercase partners of Latin Extended-B capitals (ɓ ɗ ɛ ɔ ə...) and spacing accents (ˆ ˇ ˘ ˙).
    wanted|=set(range(0x250,0x300))|set(range(0x1d00,0x1e00))|set(range(0x2070,0x20a0))|set(range(0x2c60,0x2c80))|set(range(0xa720,0xa800))|set(range(0xab30,0xab70))
    # Tie characters that have no width of their own in Noto Serif.
    wanted-={0x203f,0x2040,0x2054,0xab5b}
    wanted-=set(a.getBestCmap())
    opt=subset.Options();opt.layout_features=['*'];opt.hinting=False;opt.name_IDs=['*']
    sub=subset.Subsetter(options=opt);sub.populate(unicodes=wanted);sub.subset(b)
    with tempfile.TemporaryDirectory() as td:
        latin=Path(td)/'latin.ttf';b.save(latin)
        f=Merger().merge([str(base/'NotoSerifTamil-Bold.ttf'),str(latin)])
    add_capital_ramshorn(f)
    attach_dotted_circle(f)
    attach_latin_bases(f)
    stylize(f)
    # Preserve names across compilation, both Tamil layout tags and metadata.
    nm=f['name'];nm.names=[]
    ids={0:COPYRIGHT,1:FAMILY,2:'Bold',3:VERSION+';FWZR;'+PS,4:FAMILY+' Bold',5:'Version '+VERSION,6:PS,
         8:'Fawzar Type Studio',9:'Fawzar; based on Noto Serif Tamil by Indian Type Foundry, Tom Grace and the Monotype Design Team, and Noto Serif by the Monotype Design Team',
         10:'Ornamental Tamil display type with pointed terminals, sweeping tails and a teardrop pulli.',
         11:REPO,12:'https://github.com/fawzar',
         13:'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org',
         14:'https://openfontlicense.org'}
    for i,v in ids.items():
        nm.setName(v,i,3,1,0x409)
    f['head'].fontRevision=float(VERSION);f['head'].macStyle=1
    f['OS/2'].usWeightClass=700;f['OS/2'].fsType=0;f['OS/2'].achVendID='FWZR'
    f['OS/2'].fsSelection=0x20|0x80
    gtab=f['glyf'];ymax=max(getattr(gtab[n],'yMax',0) for n in f.getGlyphOrder());ymin=min(getattr(gtab[n],'yMin',0) for n in f.getGlyphOrder())
    asc=max(1150,ymax+24);desc=min(-520,ymin-24)
    f['hhea'].ascent=asc;f['hhea'].descent=desc;f['hhea'].lineGap=0
    o=f['OS/2'];o.sTypoAscender=asc;o.sTypoDescender=desc;o.sTypoLineGap=0;o.usWinAscent=asc;o.usWinDescent=-desc
    o.recalcUnicodeRanges(f);o.recalcCodePageRanges(f)
    f['post'].formatType=2.0;f['post'].extraNames=[];f['post'].mapping={}
    add_rendering_tables(f)
    f.recalcTimestamp=False;f['head'].created=f['head'].modified=3889756800
    dest=ROOT/'fonts/ttf'/f'{PS}.ttf';dest.parent.mkdir(exist_ok=True)
    f.save(dest)
    web=TTFont(dest,recalcTimestamp=False);web.flavor='woff2'
    (ROOT/'fonts/webfonts').mkdir(exist_ok=True);web.save(ROOT/'fonts/webfonts'/f'{PS}.woff2')
    print(dest, len(f.getGlyphOrder()),'glyphs')
if __name__=='__main__':build()
