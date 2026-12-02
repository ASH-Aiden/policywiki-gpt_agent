"""Make the official URLs in KIAT HWPX reference paragraphs clickable."""
import argparse
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZipFile
from lxml import etree as ET

HP = '{http://www.hancom.co.kr/hwpml/2011/paragraph}'

def apply(source, destination):
    if source.resolve() == destination.resolve():
        raise ValueError('Use a separate output path')
    with ZipFile(source) as inp:
        name = 'Contents/section2.xml'
        section = ET.fromstring(inp.read(name))
        used_ids = {value for path in inp.namelist() if path.startswith('Contents/section') and path.endswith('.xml')
                    for element in ET.fromstring(inp.read(path)).iter() for key, value in element.attrib.items()
                    if key in ('id', 'fieldid', 'beginIDRef')}
        index = 0
        identity = 1935404100
        for paragraph in section.iter(HP+'p'):
            if paragraph.get('styleIDRef') != '22':
                continue
            for run in paragraph.findall(HP+'run'):
                nodes = run.findall(HP+'t')
                if len(nodes) != 1 or run.find(HP+'ctrl') is not None:
                    continue
                node = nodes[0]
                url = (node.text or '').strip()
                parts = urlsplit(url) if url.startswith(('https://','http://')) else None
                if not parts or not parts.hostname or any(c.isspace() for c in url):
                    continue
                index += 1
                while str(identity) in used_ids:
                    identity += 1
                uid = str(identity)
                used_ids.add(uid)
                begin = ET.Element(HP+'ctrl')
                field = ET.SubElement(begin, HP+'fieldBegin', id=uid, type='HYPERLINK', name='', editable='0', dirty='1', zorder='-1', fieldid=uid, metaTag='')
                params = ET.SubElement(field, HP+'parameters', cnt='6', name='')
                ET.SubElement(params, HP+'integerParam', name='Prop').text = '0'
                values = {'Command': url.replace(':',r'\:',1)+';1;0;0;', 'Path':url, 'Category':'HWPHYPERLINK_TYPE_URL',
                          'TargetType':'HWPHYPERLINK_TARGET_BOOKMARK', 'DocOpenType':'HWPHYPERLINK_JUMP_CURRENTTAB'}
                for key,value in values.items():
                    ET.SubElement(params, HP+'stringParam', name=key).text=value
                node.addprevious(begin)
                node.text = f'원문 자료 {index:02d}'
                end = ET.Element(HP+'ctrl')
                ET.SubElement(end, HP+'fieldEnd', beginIDRef=uid, fieldid=uid)
                node.addnext(end)
        payload=ET.tostring(section,xml_declaration=True,encoding='utf-8',standalone=True)
        with ZipFile(destination,'w') as out:
            for item in inp.infolist():
                out.writestr(item, payload if item.filename == name else inp.read(item.filename))
    return index

if __name__ == '__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('input',type=Path)
    cli.add_argument('output',type=Path)
    a=cli.parse_args()
    print('Reference fields created:', apply(a.input, a.output))
