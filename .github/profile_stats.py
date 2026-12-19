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

def panel(title, y):
 return f'<g transform="translate(0 {y})"><rect x="1" y="1" width="378" height="144" fill="#161c25" rx="12" stroke="#323945"/><path fill="#ff793a" d="M16 30l7-15h5l-7 15zm9 0 7-15h5l-7 15z"/><text x="46" y="28" font-size="15" letter-spacing="1">{title}</text><path stroke="#343c47" d="M16 42H364"/>'

s='<svg xmlns="http://www.w3.org/2000/svg" width="380" height="300" viewBox="0 0 380 300"><g font-family="Arial" font-weight="bold" fill="#edf1f6">'
s+=panel('GITHUB STATS',0)
for i,(value,_) in enumerate(stats):
    x=48+i*95
    label=['Public','Non-fork','C# repos','Followers'][i]
    s+=f'<text x="{x}" y="90" font-size="32" text-anchor="middle">{value}</text><text x="{x}" y="119" font-size="15" text-anchor="middle" fill="#bac4d0">{label}</text>'
s+='</g>'+panel('PRIMARY LANGUAGES',154)
entries=languages.most_common()
if len(entries)>5:
    entries=entries[:4]+[('Other',sum(v for _,v in entries[4:]))]
x=16
for i,(lang,count) in enumerate(entries):
    w=348*count/n
    color=['#ff783d','#b494ff','#f8d465','#69bddf','#61d4b5'][i]
    a,b=[(16,97),(124,97),(245,97),(16,126),(124,126)][i]
    label=html.escape((lang if len(lang)<=10 else lang[:9]+'…')+' '+str(count))
    s+=f'<rect x="{x:.2f}" y="59" width="{max(1,w-2):.2f}" height="10" rx="3" fill="{color}"/><circle cx="{a+5}" cy="{b-5}" r="5" fill="{color}"/><text x="{a+17}" y="{b}" font-size="14">{label}</text>'
    x+=w
Path('stats.svg').write_text(s+'</g></g></svg>',encoding='utf8')
