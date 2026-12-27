"""Supply the CJK glyphs used by guide.py as embedded TrueType subsets.

Chromium prints the system CFF outlines as many Type 3 fragments. Some PDF
readers complain about those bounding boxes. Retain horizontal metrics and
Unicode text while converting the few needed curves with FontTools. The
installed Noto family and these subsets are distributed under the SIL OFL.
"""
from pathlib import Path
import hashlib
from lxml import html
from fontTools.ttLib import TTFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

def convert(src,dest,name,characters):
    source=TTFont(src,fontNumber=2,lazy=True)
    cmap=source.getBestCmap()
    mapping={i:cmap[i] for i in characters if i in cmap}
    names=['.notdef']+sorted(set(mapping.values())-{'.notdef'})
    data=source.getGlyphSet()
    units=source['head'].unitsPerEm
    outlines={}
    for glyph in names:
        pen=TTGlyphPen(None)
        data[glyph].draw(Cu2QuPen(pen,max_err=units/2500,reverse_direction=True))
        outlines[glyph]=pen.glyph()
    fb=FontBuilder(units,isTTF=True)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap(mapping)
    fb.setupGlyf(outlines)
    fb.setupHorizontalMetrics({glyph:source['hmtx'][glyph] for glyph in names})
    h=source['hhea']
    fb.setupHorizontalHeader(ascent=h.ascent,descent=h.descent,lineGap=h.lineGap)
    attributes=source['OS/2']
    weight=attributes.usWeightClass
    style='Bold' if weight>=600 else 'Regular'
    labels=source['name']
    fb.setupNameTable(dict(familyName=name,styleName=style,uniqueFontIdentifier=name+' '+style+' 1.0',
        fullName=name+' '+style,psName=name+'-'+style,version='Version 1.0',
        copyright=labels.getDebugName(0) or 'Copyright The Noto Project Authors',
        licenseDescription=labels.getDebugName(13) or 'SIL Open Font License 1.1',
        licenseInfoURL=labels.getDebugName(14) or 'https://openfontlicense.org'))
    fb.setupOS2(sTypoAscender=attributes.sTypoAscender,sTypoDescender=attributes.sTypoDescender,
        sTypoLineGap=attributes.sTypoLineGap,usWinAscent=attributes.usWinAscent,
        usWinDescent=attributes.usWinDescent,usWeightClass=weight,fsType=0)
    fb.setupPost(keepGlyphNames=False)
    fb.save(dest)
    source.close()
    print('Print',name,style,len(mapping),'glyphs')

def declarations(doc):
    tree=html.fromstring(doc)
    for tag in tree.xpath('//style|//svg'):
        tag.getparent().remove(tag)
    characters=sorted(set(map(ord,tree.text_content()+' 　· 0123456789')))
    folder=Path(__file__).resolve().parent.parent/'build'/'print'
    folder.mkdir(parents=True,exist_ok=True)
    key=hashlib.sha256(repr(characters).encode()).hexdigest()[:10]
    css=[]
    for family,face,weight in [('Sans','Regular',400),('Sans','Bold',700),('Serif','Bold',700)]:
        name='XiliPrint'+family
        source=Path('/usr/share/fonts/opentype/noto')/('Noto'+family+'CJK-'+face+'.ttc')
        output=folder/f'{name}-{weight}-{key}.ttf'
        if not output.exists() or output.stat().st_mtime < Path(__file__).stat().st_mtime:
            convert(source,output,name,characters)
        css.append('@font-face{font-family:"'+name+'";font-weight:'+str(weight)+';src:url("'+output.as_uri()+'") format("truetype")}')
    return '\n'.join(css)

