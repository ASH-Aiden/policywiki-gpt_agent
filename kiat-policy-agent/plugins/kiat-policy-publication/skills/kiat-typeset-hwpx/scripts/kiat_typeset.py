"""KIAT HWPX 편집. 사용: python kiat_typeset.py 입력.hwpx 출력.hwpx [--tracking -1]
PDF 조판 검수: python kiat_typeset.py 입력.hwpx 출력.hwpx --pdf 결과.pdf --renderer hwpx2pdf.py --font-dir .
원형 템플릿의 2번째 구역 요약문 표를 대상으로 괄호를 강조하며, 발행정보의 월 표기는 원형대로 유지
"""
import argparse
import importlib.util
import json
import re
import sys
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as ET

def date_style(s):
    year = r"(?:20(\d{2})|[’'](\d{2}))년\s*"
    s = re.sub(year+r"(\d{1,2})월\s*(\d{1,2})일", lambda m: f"’{m[1] or m[2]}.{int(m[3])}.{int(m[4])}.", s)
    s = re.sub(year+r"(\d{1,2})월",lambda m:f"’{m[1] or m[2]}.{int(m[3])}월",s)
    s = re.sub(r"(?<!\d)(\d{1,2})월\s*(\d{1,2})일",lambda m:f"{int(m[1])}.{int(m[2])}.",s)
    s = re.sub(r"20(\d{2})~20(\d{2})년",r"’\1~’\2년",s)
    return re.sub(r"(?<!\d)20(\d{2})년",r"’\1년",s)

def xml_bytes(tree):
    return ET.tostring(tree, xml_declaration=True, encoding='UTF-8',standalone=True)

def style_document(source, output, tracking):
    if source.resolve()==output.resolve():
        raise ValueError('입력과 출력의 경로가 같음')
    counts={'summary_parentheses':0,'paragraph_styles':0}
    with ZipFile(source) as z:
        h=ET.fromstring(z.read('Contents/header.xml'))
        styles=h.find('.//{*}charProperties')
        originals={e.get('id'):e for e in styles}
        fonts={e.get('lang').lower():{f.get('face'):f.get('id') for f in e.findall('{*}font')} for e in h.findall('.//{*}fontface')}
        bold_ids={}
        for setting in h.findall('.//{*}breakSetting'):
            setting.set('breakLatinWord','KEEP_WORD')
            setting.set('breakNonLatinWord','BREAK_WORD')
            setting.set('keepLines','1')
            counts['paragraph_styles']+=1
        if tracking:
            for prop in styles:
                space=prop.find('{*}spacing')
                if space is not None:
                    for lang in space.attrib:
                        space.set(lang,str(max(-12,int(space.get(lang))+tracking)))
        def bold(sid):
            if sid in bold_ids: return bold_ids[sid]
            canon=originals[sid]
            prop=deepcopy(canon)
            fr=prop.find('{*}fontRef')
            for lang in list(fr.attrib):
                boldfont=next((v for k,v in fonts.get(lang,{}).items() if 'KoPub' in k and '돋움' in k and 'Bold' in k),None)
                if boldfont:
                    fr.set(lang,boldfont)
            if prop.find('{*}bold') is None:
                pos=prop.find('{*}underline')
                node=ET.Element('{'+ET.QName(prop).namespace+'}bold')
                prop.insert(list(prop).index(pos) if pos is not None else len(prop),node)
            new_id=str(max(map(int,originals))+len(bold_ids)+1)
            prop.set('id',new_id)
            styles.append(prop)
            styles.set('itemCnt',str(len(styles)))
            bold_ids[sid]=new_id
            return new_id
        def emphasize(paragraph):
            direct_text=''.join(paragraph.xpath('./*[local-name()="run"]/*[local-name()="t"]/text()'))
            if not any(ch in direct_text for ch in '()（）'):return
            depth=0
            for run in list(paragraph.findall('{*}run')):
                sid=run.get('charPrIDRef','0')
                if not any((t.text or '').strip() or any(n.tail for n in t) for t in run.findall('{*}t')):continue
                pieces=[]
                def new_run(style):
                    if not pieces or pieces[-1].get('charPrIDRef')!=style:
                        n=ET.Element(run.tag,attrib=dict(run.attrib));n.set('charPrIDRef',style);pieces.append(n)
                    return pieces[-1]
                def append_string(t,template):
                    nonlocal depth
                    if not t:return
                    clusters=[]
                    for ch in t:
                        if ch in '(（':
                            depth+=1;counts['summary_parentheses']+=1
                        style=bold(sid) if depth else sid
                        if clusters and clusters[-1][0]==style:clusters[-1][1].append(ch)
                        else:clusters.append((style,[ch]))
                        if ch in ')）':
                            depth-=1
                            if depth<0:raise ValueError('닫는 괄호 불일치')
                    for style,chars in clusters:
                        n=ET.SubElement(new_run(style),template.tag,attrib=dict(template.attrib));n.text=''.join(chars)
                for child in run:
                    if ET.QName(child).localname!='t':
                        new_run(sid).append(deepcopy(child));continue
                    append_string(child.text,child)
                    for inline in child:
                        n=ET.SubElement(new_run(bold(sid) if depth else sid),child.tag,attrib=dict(child.attrib))
                        clone=deepcopy(inline);clone.tail=None;n.append(clone)
                        append_string(inline.tail,child)
                for piece in pieces: run.addprevious(piece)
                if pieces:paragraph.remove(run)
            if depth:raise ValueError('요약 문단의 괄호 불일치')
        processed={}
        for name in z.namelist():
            if not re.fullmatch(r'Contents/section\d+\.xml',name):continue
            root=ET.fromstring(z.read(name))
            for t in root.findall('.//{*}t'):
                if name!='Contents/section3.xml' and t.text:t.text=date_style(t.text)
            if name=='Contents/section1.xml':
                selection=next((tbl for tbl in root.iterfind('.//{*}tbl') if any(t.text=='요약문' for t in tbl.iterfind('.//{*}t'))),None)
                if selection is None:raise ValueError('원형 템플릿의 요약문 표를 찾지 못함')
                for para in list(selection.iterfind('.//{*}p')):emphasize(para)
            processed[name]=xml_bytes(root)
        processed['Contents/header.xml']=xml_bytes(h)
        if 'Preview/PrvText.txt' in z.namelist():
            processed['Preview/PrvText.txt']=date_style(z.read('Preview/PrvText.txt').decode('utf-8')).encode('utf-8')
        with ZipFile(output,'w') as out:
            for meta in z.infolist():out.writestr(meta,processed.get(meta.filename,z.read(meta.filename)))
    return counts

def render_checked(output,pdf,renderer,font_dir):
    spec=importlib.util.spec_from_file_location('kiat_renderer',renderer)
    module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
    original=module.TextLayout.emit_line
    invalid=set()
    boundaries=set()
    def checked(self,flow,items,ln,x,y,P,prep,first):
        if 0<ln.end<len(items) and not ln.forced:
            a,b=items[ln.end-1],items[ln.end]
            if a.k=='c' and b.k=='c' and not (a.ch.isspace() or b.ch.isspace()):
                invalid.add(''.join(i.ch or '' for i in items[max(0,ln.end-10):ln.end])+'│'+''.join(i.ch or '' for i in items[ln.end:ln.end+10]))
            boundaries.add((''.join(i.ch or '' for i in items if i.k in ('c','s')),ln.end))
        return original(self,flow,items,ln,x,y,P,prep,first)
    module.TextLayout.emit_line=checked
    try:
        report=module.convert(str(output),str(pdf),[str(font_dir)],{},None,110,False,False,False)
    finally:
        module.TextLayout.emit_line=original
    if invalid or report.get('warnings') or report.get('font_fallbacks'):
        raise ValueError(json.dumps({'어절 중간 분리':sorted(invalid),'조판 경고':report['warnings'],'대체 글꼴':report.get('font_fallbacks')},ensure_ascii=False))
    return {'pdf_pages':report['pages'],'distinct_wrapped_boundaries':len(boundaries),'split_words':len(invalid)}

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input',type=Path);ap.add_argument('output',type=Path)
    ap.add_argument('--tracking',type=int,choices=range(-5,1),default=0)
    ap.add_argument('--pdf',type=Path);ap.add_argument('--renderer',type=Path,default=Path('hwpx2pdf.py'))
    ap.add_argument('--font-dir',type=Path,default=Path('.'))
    args=ap.parse_args()
    result=style_document(args.input,args.output,args.tracking)
    if args.pdf:result.update(render_checked(args.output,args.pdf,args.renderer,args.font_dir))
    print(json.dumps(result,ensure_ascii=False))
