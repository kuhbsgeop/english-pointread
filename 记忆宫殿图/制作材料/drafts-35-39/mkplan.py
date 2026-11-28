import json;from plans_src import S,O
T={f'{t["no"]:02}':t for t in json.load(open('/workspace/ep/palace-all/topics.json'))};IPA=json.load(open('/workspace/ep/palace-all/american_ipa.json'))
for k,items in O.items():
    off=T[k]['words'];assert [i[0] for i in items]==[o[0] for o in off],k
    its=[dict(i=n+1,word=o[0],wordId=o[3],ipa=IPA[o[0]],zh=o[2],englishProp=e,prop=p,support='',type=t,bridge=b) for n,(o,(w,e,p,t,b)) in enumerate(zip(off,items))]
    json.dump(dict(topic=k,name=T[k]['name'],scene=S[k][0],englishScene=S[k][1],revision='v1',items=its),open(f'{k}_plan.json','w'),ensure_ascii=False,indent=1)
print('ok')
