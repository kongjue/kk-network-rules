#!/usr/bin/env python3
# coding: utf-8
"""Only runs locally. Never put credentials-bearing profiles into this repository."""
import argparse,copy,yaml
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE='https://raw.githubusercontent.com/kongjue/kk-network-rules/main/rules/'
NAMES={'KK-AI':'kk-ai.list','KK-V2Fly-AI':'v2fly-ai.list','KK-GoogleAuth':'kk-google-auth.list','KK-Domestic':'sukka-domestic.list'}
def build(doc):
    out=copy.deepcopy(doc); r=out['rules']; providers=out['rule-providers']
    if any(k in providers for k in NAMES):raise ValueError('already staged')
    a=r.index('DOMAIN-SUFFIX,openai.com,AI服务');b=r.index('RULE-SET,AI,AI服务')
    expected=[x+',AI服务' for x in (ROOT/'rules/kk-ai.list').read_text().splitlines() if x and not x.startswith('#')]
    if r[a:b]!=expected:raise ValueError('existing AI block differs; review manually')
    r[a:b]=['RULE-SET,KK-AI,AI服务','RULE-SET,KK-V2Fly-AI,AI服务']
    a=r.index('DOMAIN,accounts.google.com,AI服务')
    if r[a:a+2]!=['DOMAIN,accounts.google.com,AI服务','DOMAIN,oauth2.googleapis.com,AI服务']:raise ValueError('auth block differs')
    r[a:a+2]=['RULE-SET,KK-GoogleAuth,AI服务']
    r.insert(r.index('RULE-SET,Proxy,国外网站'),'RULE-SET,KK-Domestic,DIRECT')
    for k,f in NAMES.items():
        providers[k]={'type':'http','behavior':'classical','format':'text','url':BASE+f,'interval':21600,'path':'./ruleset/kk-'+f}
    assert all(doc[k]==out[k] for k in doc if k not in ('rules','rule-providers'))
    assert all(providers[k]==v for k,v in doc['rule-providers'].items())
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument('--clash',type=Path,required=True);p.add_argument('--stash',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    # Guard against accidentally publishing private configs.
    if ROOT in a.out.resolve().parents or a.out.resolve()==ROOT:raise ValueError('private output must be outside public repo')
    a.out.mkdir(parents=True,exist_ok=True);a.out.chmod(0o700)
    docs=[yaml.safe_load(v.read_text()) for v in (a.clash,a.stash)]
    assert docs[0]['rules']==docs[1]['rules'],'baseline policy divergence'
    new=[build(d) for d in docs];assert new[0]['rules']==new[1]['rules']
    for name,d in zip(('Clash-统一规则-测试.yaml','Stash-统一规则-测试.yaml'),new):
        f=a.out/name;f.write_text(yaml.safe_dump(d,allow_unicode=True,sort_keys=False));f.chmod(0o600)
    print('same rule order:',len(new[0]['rules']),'new common providers:',len(NAMES),'all other settings identical')
if __name__=='__main__':main()
