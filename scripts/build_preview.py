from pathlib import Path
import json,re,base64
from html import escape
r=Path(__file__).resolve().parents[1]; p=json.loads((r/'config/profile.json').read_text())
# Produce README and preview from one source of links; no dead links.
def picture(name,label,width='100%'):
 return f'''<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/{name}.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/{name}.svg">
  <img width="{width}" src="./assets/light/{name}.svg" alt="{label}">
</picture>'''
# One self-contained responsive image per linked card avoids per-picture fallback mismatch.
# Color scheme for embedded SVG follows the embedding document's color-scheme.
def adaptive(name,label,width):
    return f'<img width="{width}" src="./assets/auto/{name}.svg" alt="{escape(label,quote=True)}">'
def build_adaptive(name):
    versions={}
    for mode in ('dark','light'):
        raw=(r/'assets'/mode/(name+'.svg')).read_text()
        start=raw.index('>')+1; root=raw[:start]; body=raw[start:raw.rindex('</svg>')]
        # Prefix definition IDs and references so both versions can coexist.
        body=re.sub(r'\bid="([^"]+)"',lambda m:'id="'+mode+'-'+m[1]+'"',body)
        body=re.sub(r'url\(#([^\)]+)\)',lambda m:'url(#'+mode+'-'+m[1]+')',body)
        versions[mode]=body
    style='<style>.auto-dark{display:none}.auto-light{display:inline}@media(prefers-color-scheme:dark){.auto-dark{display:inline}.auto-light{display:none}}</style>'
    out=r/'assets/auto';out.mkdir(parents=True,exist_ok=True)
    (out/(name+'.svg')).write_text(root+style+'<g class="auto-dark">'+versions['dark']+'</g><g class="auto-light">'+versions['light']+'</g></svg>')
for name in ['project-blog','project-dyno','stats-languages','stats-github']+['badge-'+i['slug'] for i in p['socials']]:
    build_adaptive(name)
def wrap(s,u):return f'<a href="{escape(u,quote=True)}">{s}</a>' if u else s
# Keep all rows within a single raw HTML block. Blank Markdown paragraphs
# and standalone <br/> tags introduce inconsistent margins on linked cards.
def row(*items):
    return '<div align="center">\n'+'\n'.join(items)+'\n</div>'
rows=[
    row(picture('hero',p['name'])),
    row(picture('toolkit','Tech stack')),
    row(*(wrap(adaptive(name,item['name'],'49%'),item['link']) for name,item in zip(['project-blog','project-dyno'],p['projects']))),
    row(wrap(adaptive('stats-languages','Most Used Languages','49%'),'https://github.com/'+p['username']+'?tab=repositories'),wrap(adaptive('stats-github',p['name']+"'s GitHub Stats",'49%'),'https://github.com/'+p['username'])),
    row(picture('streak','Contribution streak')),
    row(picture('activity','Contribution Orbit')),
    row(*(wrap(adaptive('badge-'+i['slug'],i['name'],'23.5%'),i['url']) for i in p['socials']))
]
# A transparent responsive spacer avoids Markdown paragraph margins.
gap_asset='<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="8" viewBox="0 0 1180 8" aria-hidden="true"></svg>\n'
(r/'assets'/'row-gap.svg').write_text(gap_asset)
gap_row='<div align="center"><img width="100%" src="./assets/row-gap.svg" alt=""></div>'
readme='<div align="center">\n'+('\n'+gap_row+'\n').join(rows)+'\n</div>\n'
(r/'README.md').write_text(readme)
h=(r/'preview.html').read_text();badges=''.join(wrap(f'<img data-asset="badge-{i["slug"]}" src="assets/dark/badge-{i["slug"]}.svg" alt="{i["name"]}">',i['url']) for i in p['socials']);h=re.sub(r'<div class="badges">.*?</div>',f'<div class="badges">{badges}</div>',h,flags=re.S);(r/'preview.html').write_text(h)
assets={m:{f.stem:'data:image/svg+xml;base64,'+base64.b64encode(f.read_bytes()).decode() for f in (r/'assets'/m).glob('*.svg')} for m in ['dark','light']};h=h.replace('const assets=null;','const assets='+json.dumps(assets,separators=(',',':'))+';');h=re.sub(r'src="assets/dark/([^"/]+)\.svg"',lambda m:'src="'+assets['dark'][m[1]]+'"',h);(r/'preview-standalone.html').write_text(h)
