import json,sys;sys.path.insert(0,'.')
from ipa import D,conv
T={f'{t["no"]:02}':t for t in json.load(open('/workspace/ep/palace-all/topics.json'))}
raw={};out={}
for k in ['35','36','37','38','39']:
    for w in T[k]['words']:
        ws=w[0].split();prons=[D.get(x.lower(),[]) for x in ws]
        raw[w[0]]=[[' '.join(p) for p in pr] for pr in prons]
        out[w[0]]=' '.join(conv(pr[0]) if pr else '??' for pr in prons)
json.dump(raw,open('american_ipa_cmu_checks_35-39.json','w'),indent=1)
for k,v in out.items():print(k,v,raw[k])
json.dump(out,open('ipa_auto.json','w'),ensure_ascii=False,indent=1)
