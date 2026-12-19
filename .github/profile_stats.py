"""Render the public GitHub profile card using only the Python standard library."""
from pathlib import Path
import collections
import html
import json
import os
import urllib.request

def read(path):
    headers = {'Accept':'application/vnd.github+json','User-Agent':'Burakzgen-profile'}
    if os.getenv('GH_TOKEN'):
        headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
    req=urllib.request.Request('https://api.github.com/users/Burakzgen'+path,headers=headers)
    with urllib.request.urlopen(req,timeout=25) as response:
        return json.load(response)

account=read('')
items=[]
for page in range(1,account['public_repos']//100+2):
    batch=read(f'/repos?type=owner&per_page=100&page={page}&sort=full_name')
    items.extend(item for item in batch if not item['private'])
    if len(batch)<100:break
if len({item['id'] for item in items})!=account['public_repos']:
    raise RuntimeError('Incomplete repository data. Keeping the previous card.')
own=[i for i in items if not i['fork']]
languages=collections.Counter(i['language'] for i in own if i['language'])
n=sum(languages.values())
stats=[(len(items),'Public repos'),(len(own),'Non-fork repos'),(languages['C#'],'C# repos'),(account['followers'],'Followers')]
print(stats,languages)

def svg(name,h,s):
 Path(name+'.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {h}" width="1200" height="{h}"><g font-family="Arial, Helvetica, sans-serif">{s}</g></svg>',encoding='utf8',newline='\n')
def text(x,y,t,size=20,col='#e5ebf3',bold=600,extra=''):
 return f'<text x="{x}" y="{y}" font-size="{size}" fill="{col}" font-weight="{bold}" {extra}>{html.escape(str(t))}</text>'
def panel(h,title,tag):
 return f'''<defs><linearGradient id="base" x2="1" y2=".25"><stop stop-color="#1a1f29"/><stop offset="1" stop-color="#11161f"/></linearGradient></defs>
 <rect x="1" y="1" width="1198" height="{h-2}" rx="18" fill="url(#base)" stroke="#323945" stroke-width="2"/>
 <path fill="#ff793a" d="M30 49l10-21h7L37 49zm13 0 10-21h7L50 49z"/>'''+text(75,47,title,22,'#f6f8fc',700,'letter-spacing="2"')+text(1168,46,tag,19,'#a9b2c1',500,'text-anchor="end"')+'<path stroke="#343c47" d="M30 69H1170"/>'
s=panel(298,'GITHUB STATS','@Burakzgen')
symbols=['M6 3h13v18H6a2 2 0 0 1 0-4h13M4 19V5a2 2 0 0 1 2-2M9 7v5m0-2h5','M6 4v16m0-8c0-4 12 0 12-7M3 4a3 3 0 1 0 6 0 3 3 0 1 0-6 0M15 4a3 3 0 1 0 6 0 3 3 0 1 0-6 0M3 20a3 3 0 1 0 6 0 3 3 0 1 0-6 0','M7 6l-6 6 6 6m10-12 6 6-6 6m-3-15-4 18','M1 21v-2q0-5 8-5t8 5v2M5 7a4 4 0 1 0 8 0 4 4 0 1 0-8 0M17 3q7 4 0 8m1 4q5 0 5 6']
for i,(v,label) in enumerate(stats):
 x=35+i*294
 if i:s+=f'<path stroke="#343c47" d="M{x-30} 94v68"/>'
 s+=f'<path transform="translate({x} 95) scale(1.12)" d="{symbols[i]}" stroke="#ff8146" fill="none" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round"/>'+text(x+43,128,v,48,'#f8fafc',700)+text(x,163,label,21,'#bac4d0',500)
s+='<path stroke="#343c47" d="M30 187H1170"/>'+text(32,220,'Primary languages',21)+text(1167,219,f'{n} non-fork repos with a detected language',18,'#aeb9c9',400,'text-anchor="end"')
x=32
entries=languages.most_common()
if len(entries)>5:
 entries=entries[:4]+[('Other',sum(num for _,num in entries[4:]))]
for i,(name,num) in enumerate(entries):
 w=1136*num/n
 col=['#ff783d','#b494ff','#f8d465','#69bddf','#61d4b5','#df8e94'][i%6]
 s+=f'<rect x="{x:.2f}" y="235" width="{max(1,w-3):.2f}" height="10" rx="4" fill="{col}"/>'
 x+=w
 lx=39+i*227
 s+=f'<circle cx="{lx}" cy="270" r="6" fill="{col}"/>'+text(lx+16,277,(name if len(name)<=14 else name[:13]+'…')+'  '+str(num),19,'#dee4ec',500)
svg('stats',298,s)
