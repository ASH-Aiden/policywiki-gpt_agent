"""Restore source URI annotations from the rendered HWPX fields without altering PDF text."""
import argparse
from pathlib import Path
from zipfile import ZipFile
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
import fitz

def references(hwpx):
    with ZipFile(hwpx) as archive:
        section=ET.fromstring(archive.read('Contents/section2.xml'))
    for paragraph in section.iterfind('.//{*}p'):
        if paragraph.get('styleIDRef') != '22':
            continue
        active = None
        label = []
        for run in paragraph.findall('{*}run'):
            for node in run.iter():
                kind = node.tag.rsplit('}',1)[-1]
                if kind=='fieldBegin' and node.get('type')=='HYPERLINK':
                    active = node.findtext('.//{*}stringParam[@name="Path"]')
                    label = []
                elif active and kind=='t':
                    label.append(node.text or '')
                elif active and kind=='fieldEnd':
                    if urlsplit(active).scheme in ('https','http') and label:
                        yield ''.join(label).strip(),active
                    active=None

def add_links(hwpx, original, output):
    if original.resolve() == output.resolve():
        raise ValueError('Use a separate output PDF path')
    expected = list(dict.fromkeys(references(hwpx)))
    with fitz.open(original) as doc:
        for label,url in expected:
            if any(link.get('uri') == url for page in doc for link in page.get_links()):
                continue
            matches=[]
            for page in doc:
                for rect in page.search_for(label):
                    if matches and matches[-1][0]==page.number:
                        prior=matches[-1][1]
                        if abs(prior.y0-rect.y0)<1 and 0<=rect.x0-prior.x1<=12:
                            matches[-1]=(page.number,prior | rect)
                            continue
                    matches.append((page.number,rect))
            if len(matches)!=1:
                raise ValueError(f'링크 표시 위치가 유일하지 않음: {label} ({len(matches)}곳)')
            number,rect=matches[0]
            doc[number].insert_link({'kind':fitz.LINK_URI,'from':rect,'uri':url})
        doc.save(output,garbage=3,deflate=True)
    with fitz.open(output) as doc:
        found={link.get('uri') for page in doc for link in page.get_links()}
    missing={url for _,url in expected}-found
    if missing:
        raise ValueError(f'저장 후 누락된 원문 링크: {len(missing)}건')
    return len(expected)

if __name__ == '__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('hwpx',type=Path)
    cli.add_argument('rendered',type=Path)
    cli.add_argument('output',type=Path)
    a=cli.parse_args()
    print('Verified source links:',add_links(a.hwpx,a.rendered,a.output))
