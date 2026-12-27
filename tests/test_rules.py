# coding: utf-8
import sys,unittest,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from sync import valid_host,v2rows,sukka_rows
def lines(name):return [x for x in (ROOT/'rules'/name).read_text().splitlines() if x and not x.startswith('#')]
class Rules(unittest.TestCase):
 def test_v2_exact_and_suffix(self):
  self.assertEqual(v2rows('example.com\nfull:foo.example.com\nfull:ads.example.com @ads\nregexp:a\n')[0],['DOMAIN-SUFFIX,example.com','DOMAIN,foo.example.com'])
 def test_reject_wrong_types(self):
  with self.assertRaises(ValueError):v2rows('include:unknown')
  with self.assertRaises(ValueError):sukka_rows('IP-CIDR,1.2.3.0/24')
 def test_format(self):
  for name in ('kk-ai.list','kk-google-auth.list','v2fly-ai.list','sukka-domestic.list'):
   rows=lines(name);self.assertEqual(len(rows),len(set(rows)));self.assertTrue(rows)
   for x in rows:
    k,h=x.split(',');self.assertIn(k,('DOMAIN','DOMAIN-SUFFIX','DOMAIN-WILDCARD'));self.assertTrue(valid_host(h,k=='DOMAIN-WILDCARD'))
 def test_critical_ai(self):
  rows=set(lines('kk-ai.list'))
  for h in ('notebook.google.com','notebook.google','notebooklm.google.com','gemini.google.com','chatgpt.com','claude.ai'):
   self.assertIn('DOMAIN-SUFFIX,'+h,rows)
  for h in ('labstailwind.pa.googleapis.com','notebooklm.googleapis.com'):
   self.assertIn('DOMAIN,'+h,rows)
 def test_domestic(self):
  rows=lines('sukka-domestic.list')
  for h in ('taobao.com','alipay.com','jd.com','meituan.com','10086.cn','10010.com','cmbchina.com','icbc.com.cn'):
   self.assertTrue(any((h==v or h.endswith('.'+v)) if k=='DOMAIN-SUFFIX' else h==v for k,v in (x.split(',') for x in rows)),h)
 def test_no_private_config(self):
  for p in ROOT.rglob('*'):
   if p.is_file() and p.suffix in ('.list','.txt','.json','.yaml','.yml'):
    if '.git' in p.parts:continue
    s=p.read_text(errors='replace')
    self.assertNotRegex(s,r'(?im)^\s*(uuid|password|private-key|secret|token|server):')
    self.assertNotIn('sub.kongjue.top',s)
if __name__=='__main__':unittest.main()
