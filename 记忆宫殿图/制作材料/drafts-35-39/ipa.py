import json,cmudict
D=cmudict.dict()
V={'AA':'ɑ','AE':'æ','AH':'ʌ','AO':'ɔ','AW':'aʊ','AY':'aɪ','EH':'e','ER':'ɜr','EY':'eɪ','IH':'ɪ','IY':'iː','OW':'oʊ','OY':'ɔɪ','UH':'ʊ','UW':'uː'}
Cn={'B':'b','CH':'tʃ','D':'d','DH':'ð','F':'f','G':'ɡ','HH':'h','JH':'dʒ','K':'k','L':'l','M':'m','N':'n','NG':'ŋ','P':'p','R':'r','S':'s','SH':'ʃ','T':'t','TH':'θ','V':'v','W':'w','Y':'j','Z':'z','ZH':'ʒ'}
ON={('S','T'),('S','T','R'),('T','R'),('P','R'),('K','R'),('B','R'),('D','R'),('G','R'),('F','R'),('TH','R'),('P','L'),('K','L'),('B','L'),('G','L'),('F','L'),('S','L'),('S','P'),('S','K'),('S','M'),('S','N'),('K','W'),('T','W'),('S','W'),('D','W'),('S','P','R'),('S','K','R'),('M','Y'),('B','Y'),('K','Y'),('P','Y'),('F','Y'),('V','Y'),('HH','Y')}
def conv(ph):
    out=[];idx=[]
    stress=[(i,p[-1]) for i,p in enumerate(ph) if p[-1].isdigit()]
    prim=[i for i,s in stress if s=='1'];nv=len(stress)
    for i,p in enumerate(ph):
        b=p.rstrip('012');s=p[-1] if p[-1].isdigit() else None
        if s is None:out.append(Cn[b]);continue
        if b=='AH':t='ʌ' if s=='1' else 'ə'
        elif b=='ER':t='ɜr' if s=='1' else 'ər'
        elif b=='IY':t='iː' if s in '12' else 'i'
        else:t=V[b]
        out.append(t)
    marks={}
    if nv>1:
        main=prim[-1] if prim else None
        for i,s in stress:
            if i==main:marks[i]='ˈ'
            elif s in '12' and i!=main and s=='1':marks[i]='ˌ'
    for i,m in sorted(marks.items(),reverse=True):
        j=i
        while j>0 and not ph[j-1][-1].isdigit():j-=1
        cons=[c for c in ph[j:i]]
        k=len(cons)
        for n in range(len(cons),0,-1):
            seg=tuple(cons[-n:])
            if n==1 or seg in ON:k=n;break
        else:k=0
        if not cons:k=0
        out.insert(i-k,m)
    return ''.join(out)
