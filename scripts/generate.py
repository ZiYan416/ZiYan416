from pathlib import Path
from html import escape
import json, math, random, argparse, os, urllib.request, datetime, sys
from lunar_art import moon_texture, nebula_texture
ROOT=Path(__file__).resolve().parents[1]
P=json.loads((ROOT/'config/profile.json').read_text())
T=json.loads((ROOT/'config/theme.json').read_text())
W=T['width']
GAP=24
CARD_W=(W-GAP)//2
assert CARD_W*2+GAP==W

def txt(x,y,s,size=22,color='text',weight=400,anchor='start',spacing=0,italic=False):
    style='italic' if italic else 'normal'
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{c[color]}" text-anchor="{anchor}" letter-spacing="{spacing}" font-style="{style}">{escape(str(s))}</text>'
def serif(x,y,s,size=30,color='text',weight=400,anchor='start',spacing=0):
    return f'<text x="{x}" y="{y}" font-family="Georgia, Cambria, Times New Roman, serif" font-size="{size}" font-weight="{weight}" fill="{c[color]}" text-anchor="{anchor}" letter-spacing="{spacing}">{escape(str(s))}</text>'
def rect(x,y,w,h,fill='surface',stroke='border',r=18,opacity=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c[fill]}" stroke="{c[stroke] if stroke else "none"}" opacity="{opacity}"/>'
def line(x1,y1,x2,y2,color='border',op=1):
    return f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="{c[color]}" opacity="{op}"/>'
def circle(x,y,r,fill='accent',op=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c[fill]}" opacity="{op}"/>'
def svg(h,content,title,width=W):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" viewBox="0 0 {width} {h}" role="img" aria-label="{escape(title,quote=True)}" font-family="Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Arial, sans-serif">\n{content}\n</svg>\n'
def panel(h,w=W):return rect(0.5,0.5,w-1,h-1,'bg','border',20)
def section(x,y,n,label):return serif(x,y,label,29,'text',500,spacing=-.4)
# V2: shared canvas, original procedural lunar art, vector brand logos, and data-driven cards.
ICONS=json.loads((ROOT/'config/icons.json').read_text())

def logo(name,x,y,size=29):
    icon=ICONS[name]; x0,y0,x1,y1=icon['bounds']; scale=size/max(x1-x0,y1-y0)
    if icon.get('y_down',False):
        return f'<path d="{icon["path"]}" transform="translate({x+(size-(x1-x0)*scale)/2-x0*scale:.3f} {y+(size-(y1-y0)*scale)/2-y0*scale:.3f}) scale({scale:.6f})" fill="{c["accent"]}"/>'
    return f'<path d="{icon["path"]}" transform="translate({x+(size-(x1-x0)*scale)/2-x0*scale:.3f} {y+(size-(y1-y0)*scale)/2+y1*scale:.3f}) scale({scale:.6f} {-scale:.6f})" fill="{c["accent"]}"/>'

def signature(cx,cy):
    # Original Remotion centerlines reveal the original filled calligraphic outlines.
    path=ROOT/'config/signature.json'
    if not path.exists(): return ''
    spec=json.loads(path.read_text()); strokes=spec.get('strokes',[])
    if not strokes: return ''
    vb=spec.get('banner_viewBox',spec['viewBox'])
    x,y,w,h=map(float,vb.split() if isinstance(vb,str) else vb)
    if not all(math.isfinite(v) for v in (x,y,w,h)) or w<=0 or h<=0: raise ValueError('Invalid signature viewBox')
    scale=min(535/w,110/h); dx=cx-(x+w/2)*scale;dy=cy-(y+h/2)*scale
    ink=c['text']
    out='<style>@media(prefers-reduced-motion:reduce){.signature-stroke{stroke-dashoffset:0!important}}</style>'
    out+=f'<g id="personal-signature" transform="translate({dx:.4f} {dy:.4f}) scale({scale:.6f})" aria-label="{escape(P["name"],quote=True)}">'
    for i,st in enumerate(strokes):
        d=escape(st['d'],quote=True); width=float(st.get('stroke_width',3)); start=float(st.get('start_ms',i*200)); dur=float(st.get('duration_ms',800))
        if not all(math.isfinite(v) for v in (width,start,dur)) or width<=0 or start<0 or dur<=0: raise ValueError('Invalid signature stroke')
        anim=f'<animate attributeName="stroke-dashoffset" from="1" to="0" begin="{start}ms" dur="{dur}ms" fill="freeze"/>'
        line=f'<path class="signature-stroke" d="{d}" fill="none" stroke="{{ink}}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1">{anim}</path>'
        if st.get('outline_d'):
            mid=f'sj-mask-{i}'; outline=escape(st['outline_d'],quote=True)
            out+=f'<defs><mask id="{mid}" maskUnits="userSpaceOnUse" x="{x-40}" y="{y-40}" width="{w+80}" height="{h+80}">'+line.replace('{ink}','white')+'</mask></defs>'
            out+=f'<path d="{outline}" fill="{ink}" mask="url(#{mid})"/>'
        else:
            out+=line.replace('{ink}',ink)
    return out+'</g>'

def hero():
    h=354; cx,cy,r=929,174,126; rng=random.Random(416)
    mode='dark' if c is T['dark'] else 'light'
    b=panel(h)+f'''<defs>
    <radialGradient id="halo"><stop stop-color="{c['shine']}" stop-opacity=".15"/><stop offset="1" stop-color="{c['shine']}" stop-opacity="0"/></radialGradient>
    <clipPath id="bounds"><rect x="1" y="1" width="1178" height="352" rx="20"/></clipPath>
    <clipPath id="disc"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>
    </defs><g clip-path="url(#bounds)"><circle cx="{cx}" cy="{cy}" r="258" fill="url(#halo)"/>
    <image href="{nebula_texture(mode,900,270)}" width="1180" height="354" preserveAspectRatio="none"/>'''
    for i in range(152):
        x,y=rng.uniform(13,1167),rng.uniform(12,h-12);rr=rng.choices([.45,.65,.9,1.4],[45,35,17,3])[0];op=rng.uniform(.13,.64)*(.30 if x<620 else 1)
        b+=circle(round(x,1),round(y,1),rr,'accent2',round(op,2))
    for x,y in [(695,43),(1095,52),(1139,264),(762,294)]:
        b+=f'<path d="M{x-4} {y}H{x+4}M{x} {y-4}V{y+4}" stroke="{c["accent"]}" stroke-opacity=".40" stroke-width=".8"/>'+circle(x,y,1.1,'accent',.75)
    angle=-17*math.pi/180
    def point(theta,rx=194,ry=65):
        xx,yy=rx*math.cos(theta),ry*math.sin(theta)
        return cx+xx*math.cos(angle)-yy*math.sin(angle),cy+xx*math.sin(angle)+yy*math.cos(angle)
    def arc(a,b):
        pts=[point(a+(b-a)*i/180) for i in range(181)]
        return 'M'+' L'.join(f'{x:.3f} {y:.3f}' for x,y in pts)
    def satellite(layer):
        front=layer=='front';values='1;0;1' if front else '0;1;0'
        # Detailed cubesat with solar panels; back copy is painted before the opaque moon.
        body=f'''<g id="satellite-{layer}" opacity="{1 if front else 0}"><g>
        <path d="M-8 0H-25M8 0H25" stroke="{c['accent2']}" stroke-width="1.4"/>
        <g fill="{c['chip']}" stroke="{c['accent2']}" stroke-width=".8"><rect x="-30" y="-6" width="20" height="12" rx="1"/><rect x="10" y="-6" width="20" height="12" rx="1"/></g>
        <path d="M-25 -6V6M-20 -6V6M-15 -6V6M15 -6V6M20 -6V6M25 -6V6M-30 0H-10M10 0H30" stroke="{c['accent2']}" opacity=".65" stroke-width=".6"/>
        <path d="M-8 -8L2 -11 10 -6 10 8 0 12 -8 6Z" fill="{c['accent2']}" stroke="{c['accent']}" stroke-width=".8"/>
        <path d="M-8 -8L0 -3 10 -6 2 -11Z" fill="{c['accent']}"/><path d="M0 -3V12L10 8V-6Z" fill="{c['line']}"/>
        <circle cx="-4" cy="1" r="2.6" fill="{c['bg']}" stroke="{c['accent']}" stroke-width=".7"/>
        <animateMotion path="{arc(0,2*math.pi)}" dur="22s" calcMode="linear" repeatCount="indefinite" rotate="auto"/></g>
        <animate attributeName="opacity" values="{values}" keyTimes="0;0.5;1" calcMode="discrete" dur="22s" repeatCount="indefinite"/></g>'''
        return body
    b+=f'<path d="{arc(math.pi,2*math.pi)}" fill="none" stroke="{c["accent2"]}" opacity=".38" stroke-width="1.2"/>'+satellite('back')
    # Opaque fallback disc prevents rear satellite leakage even if the texture fails.
    b+=f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c["bg"]}"/><image href="{moon_texture(mode)}" x="{cx-r}" y="{cy-r}" width="{r*2}" height="{r*2}" clip-path="url(#disc)"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c["accent2"]}" stroke-opacity=".16"/>'
    b+=f'<path d="{arc(0,math.pi)}" fill="none" stroke="{c["accent2"]}" stroke-opacity=".65" stroke-width="1.4"/>'+satellite('front')+'</g>'
    # Optical center of the left text column, independent of the moon.
    tx=339
    b+=txt(tx,63,P['greeting'],24,'muted',450,'middle')
    b+=signature(tx,124) or serif(tx,151,P['name'],84,'text',500,'middle',-3)
    b+=txt(tx,196,P['headline'],27,'text',450,'middle',-.35,italic=True)
    b+=line(tx-264,222,tx+264,222,'border',.85)
    b+=txt(tx,258,P['education'],21,'muted',450,'middle')+txt(tx,290,P['research'],21,'muted',400,'middle')
    return svg(h,b,P['name']+' — '+P['headline'])

def toolkit():
    h=208;b=panel(h)+serif(W/2,40,'Tech Stack',30,'text',500,'middle')
    cw=(W-60-5*12)/6
    for i,n in enumerate(P['stack']):
        x=30+(i%6)*(cw+12);y=59+(i//6)*65
        b+=rect(x,y,cw,53,'chip',None,10)+logo(n,x+13,y+12,29)+txt(x+53,y+33,n,17,'text',550)
    return svg(h,b,'Toolkit: '+', '.join(P['stack']))

def project_art(i,x,y,w,h):
    # Original schematic illustrations; no claim of actual screenshots/model architecture.
    b=rect(x,y,w,h,'chip','border',11)
    if i==0:
        # Editorial blog browser, columns and abstract lunar thumbnail.
        b+=rect(x+22,y+17,w-44,h-34,'surface','line',8)
        for k in range(3):b+=circle(x+34+k*10,y+28,2.4,'accent2',.7)
        b+=line(x+22,y+38,x+w-22,y+38)
        b+=txt(x+36,y+59,'lunalbl.',18,'text',700,spacing=-.5)
        b+=txt(x+w-36,y+57,'JOURNAL   /   ABOUT',10,'muted',500,'end',.5)
        b+=rect(x+36,y+69,181,60,'bg',None,6)+circle(x+177,y+99,21,'accent2',.42)
        b+=f'<ellipse cx="{x+177}" cy="{y+99}" rx="30" ry="8" transform="rotate(-24 {x+177} {y+99})" stroke="{c["accent"]}" fill="none" opacity=".6"/>'
        for j,ww in enumerate([115,78,102]):b+=rect(x+47,y+82+j*12,ww,4,'muted',None,2,.55-j*.12)
        for j,ww in enumerate([193,155,181,135]):b+=rect(x+236,y+76+j*13,ww,5,'muted',None,2,.55-j*.1)
    else:
        # Conceptual medical CV pipeline: stylized polyp image -> feature hierarchy -> prediction.
        for j in range(4):b+=line(x+12,y+25+j*32,x+w-12,y+25+j*32,'grid',.16)
        b+=rect(x+20,y+34,96,92,'bg','line',8)
        b+=f'<path d="M{x+26} {y+112} Q{x+45} {y+51} {x+76} {y+70} T{x+110} {y+48} L{x+110} {y+120} Z" fill="{c["accent2"]}" opacity=".34"/><ellipse cx="{x+70}" cy="{y+86}" rx="21" ry="16" fill="{c["accent"]}" opacity=".62"/>'
        b+=f'<rect x="{x+47}" y="{y+65}" width="46" height="40" rx="3" fill="none" stroke="{c["accent"]}" stroke-dasharray="4 3"/>'
        for k in range(3):
            xx=x+159+k*78;yy=y+43+k*10
            for off in [12,6,0]:b+=rect(xx+off,yy-off,43,68-k*10,'surface','accent2',4,.92)
            b+=line(xx+55,yy+28,xx+78,yy+28,'accent2',.65)
        b+=line(x+117,y+80,x+157,y+80,'accent2',.65)+rect(x+w-83,y+51,61,57,'surface','accent2',6)+circle(x+w-52,y+80,15,'accent',.35)+f'<rect x="{x+w-70}" y="{y+63}" width="34" height="34" fill="none" stroke="{c["accent"]}"/>'
    return b

def project(i):
    p=P['projects'][i];w=CARD_W;h=304;x=1;y=1
    b=rect(.5,.5,w-1,h-1,'bg','border',20)+project_art(i,18,18,w-36,154)
    b+=serif(22,211,p['name'],32,'text',500,spacing=-.6)
    b+=txt(w-24,211,'↗',25,'muted',450,'end')
    for j,t in enumerate(p['description']):b+=txt(22,243+j*23,t,19,'muted')
    return svg(h,b,p['name']+': '+' '.join(p['description']),w)

# Shared 24px icon language: consistent optical box and stroke weight.
ICON_PATHS={
 'email':'<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m4 7 8 6 8-6"/>',
 'linkedin':'<rect x="3" y="3" width="18" height="18" rx="3" fill="currentColor" stroke="none"/><path d="M7.3 10v7m4-7v7m0-4.5c0-3.4 5.5-3.4 5.5 0V17" stroke="{BADGE_BG}" stroke-width="2"/><circle cx="7.3" cy="7" r="1" fill="{BADGE_BG}" stroke="none"/>',
 'douyin':'<path d="M14 3h3c.3 2.8 1.8 4.3 4 4.7V11a9 9 0 0 1-4-1.5v6a6 6 0 1 1-6-6v3a3 3 0 1 0 3 3z" fill="currentColor" stroke="none"/>',
 'csdn':'<path d="M19 7a8 8 0 1 0 0 10" stroke-width="2.5"/><path d="m11 9-3 3 3 3m3-6 3 3-3 3" stroke-width="1.35"/>',
 'scholar':'<path d="m2 9 10-5 10 5-10 5zM6 11v5c3 3 9 3 12 0v-5M22 9v6"/>',
 'star':'<path d="m12 3 2.7 5.6 6.3.9-4.5 4.4 1.1 6.2-5.6-3-5.6 3 1.1-6.2L3 9.5l6.3-.9z"/>',
 'commit':'<circle cx="12" cy="12" r="4"/><path d="M2 12h6m8 0h6"/>',
 'pr':'<circle cx="6" cy="5" r="2.5"/><circle cx="6" cy="19" r="2.5"/><circle cx="18" cy="19" r="2.5"/><path d="M6 7.5v9M18 16.5v-8a3 3 0 0 0-3-3h-2m2-3-3 3 3 3"/>',
 'issue':'<circle cx="12" cy="12" r="9"/><path d="M12 7v6m0 4h.01"/>',
 'repo':'<rect x="5" y="3" width="14" height="15" rx="2"/><path d="M8 21v-5l3 2 3-2v5M9 7h6"/>',
 'flame':'<path d="M12 2c1 5-3 6-3 10 0 1 1 2 2 2 2 0 3-3 3-5 3 2 5 5 5 8a7 7 0 0 1-14 0c0-4 3-7 7-15z"/>',
 'github':'<path fill="currentColor" stroke="none" d="M12 .75a11.25 11.25 0 0 0-3.56 21.92c.56.1.77-.24.77-.54v-2.1c-3.13.68-3.79-1.33-3.79-1.33-.51-1.3-1.25-1.65-1.25-1.65-1.02-.7.08-.69.08-.69 1.13.08 1.72 1.16 1.72 1.16 1.01 1.72 2.64 1.22 3.29.93.1-.73.39-1.22.71-1.5-2.5-.28-5.12-1.25-5.12-5.56 0-1.23.44-2.23 1.16-3.02-.12-.28-.5-1.43.11-2.98 0 0 .95-.3 3.09 1.15a10.74 10.74 0 0 1 5.62 0c2.14-1.45 3.08-1.15 3.08-1.15.62 1.55.24 2.7.12 2.98.72.79 1.15 1.79 1.15 3.02 0 4.32-2.63 5.27-5.14 5.55.4.35.76 1.03.76 2.08v3.11c0 .3.2.65.77.54A11.25 11.25 0 0 0 12 .75Z"/>'
}
def icon(key,x,y,size=24,color='accent'):
    return f'<g transform="translate({x} {y}) scale({size/24})" fill="none" stroke="{c[color]}" color="{c[color]}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ICON_PATHS[key].replace("{BADGE_BG}",c["surface"])}</g>'
def badge(item):
    w=278;h=64;slug=item['slug'];b=rect(14,.5,250,h-1,'surface','border',31)
    # Optical centering: icon+label group has measured approximate text width.
    label=item['name'];tw={'Email':53,'LinkedIn':83,'CSDN':59,'Google Scholar':153}[label];gx=(w-(24+13+tw))/2
    b+=icon(slug,gx,20,24)+txt(gx+37,40,label,21,'text',500)
    return svg(h,b,label,w)

def streaks(calendar):
    if not calendar:return None,None
    ds={datetime.date.fromisoformat(d['date']):d['contributionCount'] for w in calendar['weeks'] for d in w['contributionDays']}
    if not ds:return None,None
    longest=cur=0;prev=None
    for d,n in sorted(ds.items()):
        cur=cur+1 if n>0 and prev and (d-prev).days==1 else int(n>0);longest=max(longest,cur);prev=d
    d=max(ds);cur=0
    if not ds[d]:d-=datetime.timedelta(days=1)
    while ds.get(d,0)>0:cur+=1;d-=datetime.timedelta(days=1)
    return cur,longest

LANG_COLORS={'Python':'#6486a1','TypeScript':'#6688bc','CSS':'#8971ad','Vue':'#6ca58b','PLpgSQL':'#8796ab','Java':'#b48c65','JavaScript':'#c1ab6d','HTML':'#b57c72','Other':'#777780'}
def val(v): return '—' if v is None else f'{v:,}'
def stats(data):
    h=254; w=CARD_W; pad=29; bar_w=w-2*pad
    left=rect(.5,.5,w-1,h-1,'surface','border',20)
    right=rect(.5,.5,w-1,h-1,'surface','border',20)
    left+=serif(w/2,45,'Most Used Languages',30,'text',500,'middle',-.6)
    right+=serif(w/2,45,f"{P['name']}'s GitHub Stats",30,'text',500,'middle',-.6)
    bytes_=data.get('language_bytes'); pct=data.get('language_percentages'); counts=data.get('primary_languages',{})
    langs=bytes_ if bytes_ is not None else pct if pct is not None else counts
    ordered=sorted(langs.items(),key=lambda x:-x[1]);rows=ordered[:7];other=sum(v for _,v in ordered[7:]);rows+= [('Other',other)] if other else [];total=sum(v for _,v in rows)
    if total:
        left+=f'<defs><clipPath id="langbar"><rect x="{pad}" y="71" width="{bar_w}" height="12" rx="6"/></clipPath></defs><g clip-path="url(#langbar)">';pos=pad
        for i,(n,v) in enumerate(rows):
            ww=bar_w*v/total;color=LANG_COLORS.get(n,['#8d99a6','#ad9da9','#9b9a7c'][i%3]);left+=f'<rect x="{pos:.3f}" y="71" width="{ww:.3f}" height="12" fill="{color}"/>';pos+=ww
        left+='</g>'
        nrows=(len(rows)+1)//2; col_gap=24; col_w=(bar_w-col_gap)/2; yfirst=157-(nrows-1)*16.5
        for i,(n,v) in enumerate(rows):
            xx=pad+(i//nrows)*(col_w+col_gap);yy=yfirst+(i%nrows)*33;color=LANG_COLORS.get(n,['#8d99a6','#ad9da9','#9b9a7c'][i%3]);left+=f'<circle cx="{xx+7}" cy="{yy-6}" r="6" fill="{color}"/>'
            shown=f'{v:.2f}%' if bytes_ is None and pct is not None else f'{v/total:.2%}' if bytes_ is not None else str(v)
            left+=txt(xx+20,yy,n,18,'text',500)+txt(xx+col_w,yy,shown,18,'muted',500,'end')
        if bytes_ is None and pct is None:left+=txt(w/2,235,'Repository counts',15,'muted',400,'middle')
    else:left+=txt(w/2,146,'—',24,'muted',400,'middle')
    values=[('star','Total Stars Earned',data.get('stars')),('commit','Total Commits',data.get('commits')),('pr','Total PRs',data.get('pull_requests')),('issue','Total Issues',data.get('issues')),('repo','Contributed to (last year)',data.get('contributed_to'))]
    for i,(key,label,v) in enumerate(values):
        yy=83+i*33;right+=icon(key,29,yy-19,23,'accent2')+txt(64,yy,label,19,'text',550)+txt(370,yy,val(v),21,'text',650,'end')
    cx=473;cy=144
    right+=f'<circle cx="{cx}" cy="{cy}" r="56" fill="none" stroke="{c["border"]}" stroke-width="6"/><circle cx="{cx}" cy="{cy}" r="43" fill="{c["bg"]}" stroke="{c["border"]}"/>' + icon('github',cx-36,cy-36,72,'accent')
    from rank import calculate_rank
    rank=calculate_rank(data)
    if rank is not None:
        progress=100-rank['percentile']; length=2*math.pi*56; dash=length*progress/100
        right+=f'<g aria-label="GitHub Readme Stats estimated rank {rank["level"]}, percentile {rank["percentile"]:.2f}"><title>Estimated rank {rank["level"]} (GitHub Readme Stats formula)</title><circle cx="{cx}" cy="{cy}" r="56" fill="none" stroke="{c["accent"]}" stroke-width="6" stroke-linecap="round" stroke-dasharray="{dash:.4f} {length:.4f}" transform="rotate(-90 {cx} {cy})"><animate attributeName="stroke-dasharray" from="0 {length:.4f}" to="{dash:.4f} {length:.4f}" dur="1s" fill="freeze"/></circle></g>'
    return svg(h,left,'Most Used Languages',w),svg(h,right,f"{P['name']}'s GitHub Stats",w)

def streak(data):
    h=236;b=panel(h);cal=data.get('calendar');cur,longest=streaks(cal)
    v=data.get('streak_summary') or {'total':cal['totalContributions'] if cal else None,'current':cur,'longest':longest}
    for x in (W/3,2*W/3):b+=line(x,34,x,204,'border')
    for i,(label,k) in enumerate([('Total Contributions','total'),('Current Streak','current'),('Longest Streak','longest')]):
        x=W*(i+.5)/3
        if i==1:
            b+=f'<circle cx="{x}" cy="91" r="57" fill="none" stroke="{c["border"]}" stroke-width="5"/><path d="M {x-15} 36 A57 57 0 1 0 {x+15} 36" fill="none" stroke="{c["accent"]}" stroke-width="5" stroke-linecap="round"/>'
            b+=rect(x-16,18,32,32,'bg',None,16)+icon('flame',x-13,19,26,'accent')
            b+=serif(x,105,val(v.get(k)),47,'text',500,'middle')
        else:b+=serif(x,105,val(v.get(k)),52,'text',500,'middle')
        b+=serif(x,170,label,25,'text' if i==1 else 'muted',500,'middle')
        if v.get(k+'_dates'):b+=txt(x,201,v[k+'_dates'],19,'muted',400,'middle')
    return svg(h,b,'Contribution streak')

def activity(data):
    h=260;mode='dark' if c is T['dark'] else 'light';b=panel(h)+f'<defs><clipPath id="starfield-clip"><rect x="1" y="1" width="1178" height="258" rx="20"/></clipPath></defs><g clip-path="url(#starfield-clip)"><image href="{nebula_texture(mode,900,200,"activity")}" width="1180" height="260" preserveAspectRatio="none"/>'
    rng=random.Random(126416)
    # Original deterministic, vertically drifting stars inspired by Galaga preview.
    for i in range(100):
        x=rng.uniform(4,W-4);r=rng.uniform(.5,1.65);speed=rng.uniform(5,14);phase=rng.random();y=-4+phase*(h+8);opacity=rng.uniform(.12,.52)
        b+=f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{c["accent2"]}" opacity="{opacity:.2f}"><animate attributeName="cy" from="-4" to="{h+4}" begin="{-phase*speed:.3f}s" dur="{speed:.3f}s" repeatCount="indefinite"/></circle>'
    b+='</g>'+serif(590,40,'Contribution Orbit',30,'text',500,'middle')
    cal=data.get('calendar');weeks=cal['weeks'][-53:] if cal else [];x0=107;y0=88;dx=19.35;dy=18;sz=14
    counts=[d['contributionCount'] for w in weeks for d in w['contributionDays']];maximum=max(counts+[1]);cells={}
    for i,w in enumerate(weeks):
        for d in w['contributionDays']:cells[i,(datetime.date.fromisoformat(d['date']).weekday()+1)%7]=d['contributionCount']
    for i in range(53):
        for j in range(7):
            n=cells.get((i,j),0);x=x0+i*dx;y=y0+j*dy
            b+=rect(x,y,sz,sz,'accent2' if n else 'ghost',None,3,(.30+.70*math.log1p(n)/math.log1p(maximum)) if n else 1)
    for j,label in [(1,'MON'),(3,'WED'),(5,'FRI')]:b+=txt(30,y0+j*dy+11,label,12,'muted',500)
    # Satellite surveys the real calendar, with pulse; doesn't change contributions.
    if cal:
        last_month=None
        for i,w in enumerate(weeks):
            if not w['contributionDays']:continue
            d=datetime.date.fromisoformat(w['contributionDays'][0]['date']);m=d.month
            if m!=last_month:b+=txt(x0+i*dx,73,d.strftime('%b'),12,'muted',500);last_month=m
    else:b+=txt(x0,73,'Awaiting GitHub sync',12,'muted',600,spacing=.9)
    end=x0+52*dx+7;start=x0+7
    b+=f'<path d="M{start} 81 H{end} Q{end+12} 81 {end+12} 93 V201 Q{end+12} 213 {end} 213 H{start} Q{start-12} 213 {start-12} 201 V93 Q{start-12} 81 {start} 81" fill="none" stroke="{c["accent2"]}" stroke-opacity=".4" stroke-dasharray="3 5"/>'
    path=f'M0 0 H{end-start} Q{end-start+12} 0 {end-start+12} 12 V120 Q{end-start+12} 132 {end-start} 132 H0 Q-12 132 -12 120 V12 Q-12 0 0 0'
    b+=f'<g transform="translate({start} 81)"><g><rect x="-14" y="-3" width="9" height="6" rx="1" fill="{c["accent2"]}"/><rect x="5" y="-3" width="9" height="6" rx="1" fill="{c["accent2"]}"/><rect x="-4" y="-5" width="8" height="10" rx="2" fill="{c["accent"]}"/><circle r="12" fill="none" stroke="{c["accent"]}" opacity=".35"><animate attributeName="r" values="8;17;8" dur="2s" repeatCount="indefinite"/></circle><animateMotion path="{path}" dur="24s" repeatCount="indefinite" rotate="auto"/></g></g>'
    b+=txt(1150,240,'' if not cal else f'{cal["totalContributions"]:,} contributions',17,'muted',500,'end')
    return svg(h,b,'Contribution Orbit — '+('awaiting GitHub sync' if not cal else 'GitHub contribution calendar'))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--sync',action='store_true');args=ap.parse_args()
    if args.sync:
        import sync;sync.main()
    data=json.loads((ROOT/'data/snapshot.json').read_text())
    for mode in ('dark','light'):
        c=T[mode];out=ROOT/'assets'/mode;out.mkdir(parents=True,exist_ok=True)
        (out/'projects.svg').unlink(missing_ok=True)
        (out/'stats.svg').unlink(missing_ok=True)
        languages,github_stats=stats(data)
        for old in out.glob('badge-*.svg'):
            if old.stem[6:] not in {item['slug'] for item in P['socials']}: old.unlink()
        for name,content in [('hero',hero()),('toolkit',toolkit()),('project-blog',project(0)),('project-dyno',project(1)),('stats-languages',languages),('stats-github',github_stats),('streak',streak(data)),('activity',activity(data))]+[(f'badge-{item["slug"]}',badge(item)) for item in P['socials']]:
            (out/(name+'.svg')).write_text(content,encoding='utf-8')
