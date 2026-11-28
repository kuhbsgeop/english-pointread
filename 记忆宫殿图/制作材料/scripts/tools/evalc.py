import sys; sys.path.insert(0,'.'); from optimize import score, T, L
from compose2 import W
def ev(topic, choice):
    s,i,g=score(topic,choice)
    wm={w[0]:w for w in T[topic]['words']}
    sp=[{'word':w,'ipa':wm[w][1],'zh':wm[w][2],'xPct':x,'yPct':y,'gapPx':18,'cardPos':p} for w,(x,y,p) in choice]
    b=L.boxes(sp); pairs=[]
    for m in range(len(b)):
        for n in range(m+1,len(b)):
            a,c=b[m],b[n]
            xo=a[1]<c[3]+12 and c[1]<a[3]+12; yo=a[2]<c[4] and c[2]<a[4]
            if yo and not xo: pairs.append((round(max(c[1]-a[3],a[1]-c[3])/W*100,2),a[0],c[0]))
    print(i, sorted(pairs)[:5])
