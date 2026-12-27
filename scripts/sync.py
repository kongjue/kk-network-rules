#!/usr/bin/env python3
# coding: utf-8
import hashlib,json,re,urllib.request,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
V2='https://raw.githubusercontent.com/v2fly/domain-list-community/master/'
SUKKA='https://raw.githubusercontent.com/SukkaLab/ruleset.skk.moe/master/Clash/non_ip/domestic.txt'
SUKKA_LICENSE='https://raw.githubusercontent.com/SukkaW/Surge/master/LICENSE'
HOST=re.compile(r'(?=.{1,253}$)(?:[a-z0-9*?](?:[a-z0-9*?-]{0,61}[a-z0-9*?])?\.)+[a-z0-9*?][a-z0-9*?-]{0,62}$',re.I)
def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'kk-network-rules/1.0'})
    with urllib.request.urlopen(req,timeout=25) as r:
        raw=r.read(4*1024*1024+1)
    if not raw or len(raw)>4*1024*1024:raise ValueError('unexpected source size')
    return raw.decode('utf-8')
def valid_host(s,wild=False):
    return bool(HOST.fullmatch(s)) and (wild or not any(c in s for c in '*?'))
def v2rows(s):
    out=[]; skipped=[]
    for l in s.splitlines():
        l=l.split('#',1)[0].strip()
        if not l:continue
        if ' @' in l:
            skipped.append(l);continue # keep explicit telemetry/ads out of discretionary AI additions
        if l.startswith('regexp:'):
            skipped.append(l);continue # preserve common simple domain semantics
        kind,sep,h=l.partition(':')
        if not sep: kind,h='DOMAIN-SUFFIX',kind
        elif kind=='full':kind='DOMAIN'
        elif kind=='domain':kind='DOMAIN-SUFFIX'
        else:raise ValueError('unrecognized V2Fly entry: '+kind)
        if not valid_host(h):raise ValueError('invalid V2Fly domain')
        out.append(kind+','+h.lower())
    return out,skipped
def sukka_rows(s):
    out=[]
    for l in s.splitlines():
        l=l.strip()
        if not l or l.startswith('#'):continue
        kind,sep,h=l.partition(',')
        if not sep or kind not in ('DOMAIN','DOMAIN-SUFFIX','DOMAIN-WILDCARD') or not valid_host(h,kind=='DOMAIN-WILDCARD'):
            raise ValueError('invalid Sukka rule format: '+kind)
        out.append(kind+','+h.lower())
    return out
def unique(a):return list(dict.fromkeys(a))
def render(title,items):return '# '+title+'\n'+'\n'.join(unique(items))+'\n'
def main():
    files={};meta={};allrows=[]
    def source(rel,url):
        s=fetch(url);files[rel]=s;meta[rel]={'url':url,'sha256':hashlib.sha256(s.encode()).hexdigest()};return s
    for name in ('google-deepmind','openai','anthropic'):
        rows,skipped=v2rows(source('upstream/v2fly/'+name,V2+'data/'+name))
        if not 10<=len(rows)<=500:raise ValueError('unexpected V2Fly count '+name)
        meta['upstream/v2fly/'+name]['valid_rows']=len(rows)
        meta['upstream/v2fly/'+name]['excluded_attribute_or_regexp']=len(skipped)
        allrows+=rows
    rows=sukka_rows(source('upstream/sukka/domestic.txt',SUKKA))
    if not 400<=len(rows)<=8000:raise ValueError('unexpected Sukka count')
    for expected in ('notebook.google.com','notebooklm.googleapis.com','gemini.google.com','chatgpt.com','claude.ai'):
        if not any(x.endswith(','+expected) for x in allrows):raise ValueError('required AI domain missing: '+expected)
    for expected in ('taobao.com','alipay.com','jd.com','meituan.com','10086.cn'):
        if not any(x.endswith(','+expected) for x in rows):raise ValueError('required domestic domain missing: '+expected)
    source('upstream/v2fly/LICENSE',V2+'LICENSE')
    source('upstream/sukka/LICENSE',SUKKA_LICENSE)
    files['rules/v2fly-ai.list']=render('V2Fly domain-list-community (MIT); source snapshots and license in upstream/v2fly',allrows)
    files['rules/sukka-domestic.list']=render('Sukka domestic rules (AGPL-3.0); source and license in upstream/sukka',rows)
    files['upstream/manifest.json']=json.dumps(meta,ensure_ascii=False,indent=2,sort_keys=True)+'\n'
    # No updates are written until every source has passed format and minimum-coverage checks.
    for rel,s in files.items():
        p=ROOT/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8')
    print('v2fly AI:',len(unique(allrows)),'Sukka domestic:',len(unique(rows)))
if __name__=='__main__':main()
