from pathlib import Path
import xml.etree.ElementTree as ET, datetime
import generate as g
root=Path(__file__).resolve().parents[1]
for mode in ('dark','light'):
    files=list((root/'assets'/mode).glob('*.svg'));assert len(files)==12
    for f in files:
        x=ET.parse(f).getroot(); w=278 if f.stem.startswith('badge-') else 578 if f.stem.startswith(('project-','stats-')) else 1180
        assert int(x.get('width'))==w and int(x.get('viewBox').split()[2])==w,f
        assert '<script' not in f.read_text() and '·' not in f.read_text(),f
    ns={'s':'http://www.w3.org/2000/svg'};tree=ET.parse(root/'assets'/mode/'hero.svg').getroot();back=tree.find('.//s:g[@id="satellite-back"]',ns);front=tree.find('.//s:g[@id="satellite-front"]',ns); assert back is not None and front is not None
    assert back.find('.//s:animateMotion',ns).get('path')==front.find('.//s:animateMotion',ns).get('path')
    assert back.find('s:animate',ns).get('values')=='0;1;0' and front.find('s:animate',ns).get('values')=='1;0;1'
assert '·' not in (root/'README.md').read_text()
start=datetime.date(2026,12,1)
cal={'totalContributions':5,'weeks':[{'contributionDays':[{'date':(start+datetime.timedelta(days=i)).isoformat(),'contributionCount':v} for i,v in enumerate([1,1,0,1,1,1,0])]}]}
assert g.streaks(cal)==(3,3) and g.streaks(None)==(None,None)
print('24 SVGs, widths, copy, orbit layering and streak calculations validated')
import json
from urllib.parse import urlparse
p=json.loads((root/'config/profile.json').read_text())
assert [x['slug'] for x in p['socials']]==['email','linkedin','csdn','scholar']
assert all(urlparse(x['url']).scheme in ('mailto','https') for x in p['socials'])
assert not list(root.glob('assets/*/badge-douyin.svg'))
for mode in ('dark','light'):
    hero=ET.parse(root/'assets'/mode/'hero.svg').getroot()
    images=hero.findall('.//s:image',ns)
    assert len(images)==2
    import base64, io
    from PIL import Image
    for im in images:
        uri=im.get('href','')
        assert uri.startswith(('data:image/png;base64,','data:image/webp;base64,'))
        with Image.open(io.BytesIO(base64.b64decode(uri.split(',',1)[1]))) as decoded:
            decoded.load()
            assert decoded.mode=='RGBA'
    activity=ET.parse(root/'assets'/mode/'activity.svg').getroot()
    layers=[e for e in activity.findall('.//s:g',ns) if e.get('id','').startswith('star-layer-')]
    assert 1<=len(layers)<=10
    assert sum(len(e.findall('s:circle',ns)) for e in layers)==200
    assert not activity.findall('.//s:animate[@attributeName="cy"]',ns)
    for layer in layers:
        motion=layer.find('s:animateTransform',ns)
        assert motion is not None and motion.get('to')=='0 268'
        stars=layer.findall('s:circle',ns)
        for first,second in zip(stars[::2],stars[1::2]):
            assert first.get('cx')==second.get('cx') and first.get('r')==second.get('r')
            assert first.get('opacity')==second.get('opacity')
            assert abs(float(first.get('cy'))-float(second.get('cy'))-268)<.02
    assert activity.find('.//s:animateMotion',ns) is not None
    assert activity.find('.//s:animate[@attributeName="r"]',ns) is not None
print('Social configuration and embedded lunar/nebula textures validated')

for mode in ('dark','light'):
    hero=(root/'assets'/mode/'hero.svg').read_text()
    assert 'R&amp;D Engineer' not in hero and 'AI agents' not in hero
    assert 'AI-Native Product Builder' in hero
print('Simplified hero copy validated')

for mode in ('dark','light'):
    for name in ('project-blog','project-dyno','stats-languages','stats-github'):
        tree=ET.parse(root/'assets'/mode/(name+'.svg')).getroot()
        assert tree.get('width')=='578'
    tree=ET.parse(root/'assets'/mode/'hero.svg').getroot()
    assert any(e.text=='AI-Native Product Builder' and e.get('font-style')=='italic' and e.get('text-anchor')=='middle' for e in tree.findall('.//s:text',ns))
    assert any(e.text=='👋 Hello, here is' for e in tree.findall('.//s:text',ns))
    tree=ET.parse(root/'assets'/mode/'toolkit.svg').getroot()
    assert any(e.text=='Tech Stack' and float(e.get('x'))==590 and e.get('text-anchor')=='middle' for e in tree.findall('.//s:text',ns))
print('Equal card grid, greeting, centered title and italic headline validated')

assert set(("HarmonyOS", "Linux")).issubset(p["stack"])
assert not set(("TypeScript", "JavaScript")).intersection(p["stack"])
assert "<button" not in (root/"README.md").read_text()
assert "header{position:absolute" in (root/"preview.html").read_text()
print("V9 technology icons and preview-only overlay validated")

from rank import calculate_rank
assert calculate_rank({}) is None
sample=dict(commits=0,pull_requests=0,issues=0,reviews=0,stars=0,followers=0)
assert calculate_rank(sample)=={'level':'C','percentile':100}
sample['commits']=1000
assert abs(calculate_rank(sample)['percentile']-91.6666666667)<1e-6
if (root/'config/signature.svg').exists():
    original=ET.parse(root/'config/signature.svg').getroot()
    original_style=original.find('s:style',ns).text
    for mode in ('dark','light'):
        hero=ET.parse(root/'assets'/mode/'hero.svg').getroot()
        signature=hero.find('.//s:svg[@id="personal-signature"]',ns)
        assert signature is not None and signature.get('width')=='365' and signature.get('data-mode')==mode
        assert len(signature.findall('.//s:mask',ns))==len(original.findall('.//s:mask',ns))
        style=signature.find('s:style',ns).text
        import re
        assert re.findall(r'@keyframes\s+([\w-]+)',style)==re.findall(r'@keyframes\s+([\w-]+)',original_style)
        assert '30s linear 1.75s infinite' in style and 'prefers-reduced-motion' in style
print('Original signature loop, dimensions, masks and rank formula validated')

# Optical grid and consistent vertical spacing.
for mode in ('dark','light'):
    hero=ET.parse(root/'assets'/mode/'hero.svg').getroot()
    assert hero.get('height')=='354'
    copy={e.text:e for e in hero.findall('s:text',ns)}
    for label,y in [(p['greeting'],67),(p['headline'],209),(p['education'],268),(p['research'],296)]:
        e=copy[label];assert float(e.get('x'))==339 and float(e.get('y'))==y and e.get('text-anchor')=='middle'
    sign=hero.find('.//s:svg[@id="personal-signature"]',ns)
    if sign is not None:
        assert abs(float(sign.get('x'))+float(sign.get('width'))/2-339)<.001
        assert abs(float(sign.get('y'))+float(sign.get('height'))/2-131)<.001
readme=(root/'README.md').read_text()
assert 'row-gap.svg' not in readme
assert '\n\n' not in readme
assert readme.count('<div align="center">')==7
assert '<br/>' not in (root/'README.md').read_text()
print('Banner optical grid and compact six-row README validated')

assert 'project-blog.svg' not in readme and 'project-dyno.svg' not in readme
assert 'data-asset="project-blog"' not in (root/'preview.html').read_text()
assert 'data-asset="project-dyno"' not in (root/'preview.html').read_text()
