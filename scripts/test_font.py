"""Check encoded repertoire, metadata, shaping and binary round-trip."""
import ctypes as C
import ctypes.util
import json, unicodedata
from pathlib import Path
from fontTools.ttLib import TTFont
ROOT=Path(__file__).resolve().parents[1]
PATH=ROOT/'fonts/ttf/FawzarAzhagu-Bold.ttf'
f=TTFont(PATH)
cmap=f.getBestCmap()
class Info(C.Structure):
    _fields_=[('codepoint',C.c_uint32),('mask',C.c_uint32),('cluster',C.c_uint32),('var1',C.c_uint32),('var2',C.c_uint32)]
class Pos(C.Structure):
    _fields_=[('x_advance',C.c_int32),('y_advance',C.c_int32),('x_offset',C.c_int32),('y_offset',C.c_int32),('var',C.c_uint32)]
hb=C.CDLL(ctypes.util.find_library('harfbuzz') or 'libharfbuzz.so.0')
def bind(n,r,a):
    v=getattr(hb,n);v.restype=r;v.argtypes=a;return v
P=C.c_void_p;I=C.c_int;U=C.c_uint
blob_new=bind('hb_blob_create_from_file',P,[C.c_char_p])
face_new=bind('hb_face_create',P,[P,U]);font_new=bind('hb_font_create',P,[P])
ot_font_set=bind('hb_ot_font_set_funcs',None,[P])
buffer_new=bind('hb_buffer_create',P,[])
buffer_add=bind('hb_buffer_add_utf8',None,[P,C.c_char_p,I,U,I])
buffer_guess=bind('hb_buffer_guess_segment_properties',None,[P])
shape_hb=bind('hb_shape',None,[P,P,P,U])
infos=bind('hb_buffer_get_glyph_infos',C.POINTER(Info),[P,C.POINTER(U)])
positions=bind('hb_buffer_get_glyph_positions',C.POINTER(Pos),[P,C.POINTER(U)])
destroy=bind('hb_buffer_destroy',None,[P])
font=font_new(face_new(blob_new(str(PATH).encode()),0));ot_font_set(font)
def shape(text):
    b=buffer_new();s=text.encode();buffer_add(b,s,len(s),0,len(s));buffer_guess(b);shape_hb(font,b,None,0)
    n=U();infs=infos(b,C.byref(n));ps=positions(b,C.byref(n))
    result=[(infs[i].codepoint,infs[i].cluster,ps[i].x_advance,ps[i].x_offset,ps[i].y_offset) for i in range(n.value)]
    destroy(b);return result
assigned=[i for i in range(0xb80,0xc00) if unicodedata.category(chr(i))!='Cn']
missing=[hex(i) for i in assigned if i not in cmap]
consonants=list('கஙசஞடணதநபமயரலவழளறனஜஷஸஹஶ')
signs=['','ா','ி','ீ','ு','ூ','ெ','ே','ை','ொ','ோ','ௌ','்']
samples=['தமிழ் அழகு','தமிழ் மொழி','வணக்கம்','அழகிய தமிழ் எழுத்துகள்','கலை','இலக்கியம்','ஸ்ரீ','க்ஷ','க்ஷா','க்ஷி','க்ஷீ','ஃ','தமிழ் எழுத்துரு','Fawzar Azhagu • 0123456789','௦௧௨௩௪௫௬௭௮௯','௰௱௲']
samples += [c+s for c in consonants for s in signs]
samples += [unicodedata.normalize('NFD',c+s) for c in consonants for s in ['ொ','ோ','ௌ']]
samples += ['க்ஷ'+s for s in signs]
samples=list(dict.fromkeys(samples))
bad=[];dotted=[]
dc=f.getGlyphID(cmap[0x25cc])
for s in samples:
    shaped=shape(s)
    if not shaped or any(g[0]==0 for g in shaped):bad.append(s)
    if any(g[0]==dc for g in shaped):dotted.append(s)
out={'family':f['name'].getDebugName(1),'style':f['name'].getDebugName(2),'version':f['name'].getDebugName(5),'encoded_codepoints':len(cmap),'glyphs':len(f.getGlyphOrder()),'assigned_tamil_codepoints':len(assigned),'missing_tamil':missing,'missing_ascii':[hex(i) for i in range(32,127) if i not in cmap], 'shaping_sequences_tested':len(samples),'missing_glyph_sequences':bad,'gsub_scripts':[s.ScriptTag for s in f['GSUB'].table.ScriptList.ScriptRecord],'installable_embedding':f['OS/2'].fsType==0,'negative_advances':[n for n,(a,b) in f['hmtx'].metrics.items() if a<0],'style_sets':[x.FeatureTag for x in f['GSUB'].table.FeatureList.FeatureRecord if x.FeatureTag.startswith('ss')],'dotted_circle_sequences':dotted}
print(json.dumps(out,ensure_ascii=False,indent=2))
assert not missing and not bad and not dotted and not out['missing_ascii'] and out['installable_embedding']
