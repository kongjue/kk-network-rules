#!/usr/bin/env python3
# coding: utf-8
"""Only runs locally. Never put credentials-bearing profiles into this repository."""
import argparse,copy,json,urllib.parse,yaml
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def manifest():
    m=json.loads((ROOT/'routing.json').read_text())
    assert set(m)=={'rules','rule-providers'}
    for name,p in m['rule-providers'].items():
        assert set(p)<= {'type','behavior','format','interval','url'}
        u=urllib.parse.urlsplit(p['url'])
        assert u.scheme=='https' and u.netloc=='raw.githubusercontent.com' and not u.query and not u.fragment
        assert p['behavior']=='classical' and p['format']=='text'
    assert m['rules'][-1].startswith('MATCH,')
    return m
def build(doc):
    m=manifest();out=copy.deepcopy(doc);old=doc['rule-providers']
    groups={g['name'] for g in doc['proxy-groups']}|{'DIRECT','REJECT','REJECT-DROP'}
    providers={}
    for name,p in m['rule-providers'].items():
        # Preserve only platform-specific download transport and cache-path settings
        # from the existing configuration. Common rule source and order are authoritative.
        q=copy.deepcopy(old.get(name,{}));q.update(p)
        # Stash omits optional type/path on its existing remote providers.
        baseline=old.get(name) or next(iter(old.values()))
        if 'type' not in baseline:q.pop('type',None)
        if 'path' not in q and 'path' in baseline:q['path']='./ruleset/kk-'+p['url'].split('/')[-1]
        providers[name]=q
    for rule in m['rules']:
        p=rule.split(',')
        target=p[1] if p[0]=='MATCH' else p[2]
        assert target in groups, f'undefined policy group: {target}'
        if p[0]=='RULE-SET':assert p[1] in providers
    out['rules']=m['rules'];out['rule-providers']=providers
    assert all(doc[k]==out[k] for k in doc if k not in ('rules','rule-providers'))
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument('--clash',type=Path,required=True);p.add_argument('--stash',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    if ROOT in a.out.resolve().parents or a.out.resolve()==ROOT:raise ValueError('private output must be outside public repo')
    a.out.mkdir(parents=True,exist_ok=True);a.out.chmod(0o700)
    raw=[v.read_text() for v in (a.clash,a.stash)]
    docs=[yaml.safe_load(v) for v in raw]
    # A Stash subscription marker contains the user's private link. Preserve it
    # only inside the explicitly private output directory, never in the manifest.
    first=raw[1].splitlines()[0] if raw[1] else ''
    marker=first+'\n' if first.startswith('#SUBSCRIBED https://') else ''
    new=[build(d) for d in docs];assert new[0]['rules']==new[1]['rules']
    for name,d in zip(('Clash-统一规则-测试.yaml','Stash-统一规则-测试.yaml'),new):
        f=a.out/name;f.write_text((marker if name.startswith('Stash') else '')+yaml.safe_dump(d,allow_unicode=True,sort_keys=False));f.chmod(0o600)
    print('same rule order:',len(new[0]['rules']),'providers:',len(new[0]['rule-providers']),'all other settings identical')
if __name__=='__main__':main()
