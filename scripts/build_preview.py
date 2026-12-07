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
def wrap(s,u):return f'<a href="{escape(u,quote=True)}">{s}</a>' if u else s
readme='<div align="center">\n\n'+picture('hero',p['name'])+'\n\n<br/>\n\n'+picture('toolkit','Tech stack')+'\n\n<br/>\n\n'
readme+='\n'.join(wrap(picture(name,item['name'],'49%'),item['link']) for name,item in zip(['project-blog','project-dyno'],p['projects']))
readme+='\n\n<br/>\n\n'+'\n'.join([wrap(picture('stats-languages','Most Used Languages','49%'),'https://github.com/'+p['username']+'?tab=repositories'),wrap(picture('stats-github',p['name']+"'s GitHub Stats",'49%'),'https://github.com/'+p['username'])])
for name,label in [('streak','Contribution streak'),('activity','Contribution Orbit')]:readme+='\n\n<br/>\n\n'+picture(name,label)
readme+='\n\n<br/>\n\n'+'\n'.join(wrap(picture('badge-'+i['slug'],i['name'],'23.5%'),i['url']) for i in p['socials'])+'\n\n</div>\n'
(r/'README.md').write_text(readme)
h=(r/'preview.html').read_text();badges=''.join(wrap(f'<img data-asset="badge-{i["slug"]}" src="assets/dark/badge-{i["slug"]}.svg" alt="{i["name"]}">',i['url']) for i in p['socials']);h=re.sub(r'<div class="badges">.*?</div>',f'<div class="badges">{badges}</div>',h,flags=re.S);(r/'preview.html').write_text(h)
assets={m:{f.stem:'data:image/svg+xml;base64,'+base64.b64encode(f.read_bytes()).decode() for f in (r/'assets'/m).glob('*.svg')} for m in ['dark','light']};h=h.replace('const assets=null;','const assets='+json.dumps(assets,separators=(',',':'))+';');h=re.sub(r'src="assets/dark/([^"/]+)\.svg"',lambda m:'src="'+assets['dark'][m[1]]+'"',h);(r/'preview-standalone.html').write_text(h)
