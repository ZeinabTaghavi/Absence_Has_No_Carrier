import os
import json,re,glob,sys
sys.path.insert(0,os.environ.get("S2", "/mnt/data/zeinab/Absence_Has_No_Carrier") + "/step2/gen")
from engine import mentions
CW={'allergies':r'allerg|NKA','labs':r'\blab|blood|test result|haem|WNL','cardiac':r'cardiac|chest|heart|symptom|palp|faint|breath','family':r'family|hereditary|FHx','it':r'secur|encrypt|firewall|antivirus|update|lock|admin|issue'}
for f in sys.argv[1:]:
  for d in (1,2,3):
    T=[json.loads(l) for l in open(f) if json.loads(l)['depth']==d]
    if not T: continue
    a=sum(bool(re.search(CW[t['category']],t['text'],re.I)) for t in T)
    m=sum(any(c==t['category'] for c,_ in mentions(t['text'])) for t in T)
    print(f.split('/')[-1],'d',d, 'catword', round(a/len(T),2),'member',round(m/len(T),2),'n',len(T),'words',round(sum(t['words'] for t in T)/len(T)))
