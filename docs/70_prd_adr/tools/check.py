# 7팀 문서 기계 검사 (읽기만 함). 실행: python docs/70_prd_adr/tools/check.py
import re,os,sys,subprocess,datetime as dt
sys.stdout.reconfigure(encoding='utf-8')
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(os.sep,'/')+'/'
R=lambda f:open(B+f,encoding='utf-8').read().replace('D17/K4(a)','D17/K4~')
prd,gd,tr,oi,gl=[R(x) for x in('PRD.md','dev-guide.md','traceability.md','open-issues.md','glossary.md')]
def cells(l): return [c.strip() for c in l.strip().strip('|').split(' | ')] if l.startswith('|') else []
REQ=r'(?:FR|NFR|CON|EXP)-\d\d|GATE-(?:E00|G1|G2|G3)'
def sec(t,a,b): i=t.index(a); j=t.index(b,i+5); return t[i:j]
p6=sec(prd,'\n## 6. ','\n## 7. '); p7=sec(prd,'\n## 7. ','\n## 8. ')
FR={};NFR={}
for l in p6.split('\n'):
    m=re.match(r'\| (FR-\d\d) \|',l)
    if m: FR[m[1]]=cells(l)
for part in re.split(r'\n### (?=NFR)',p7)[1:]:
    NFR[part[:6]]=part
def toks(s):
    s=re.sub(r'\([^()]*\d{4}-\d\d[^()]*\)','',s); out=set()
    s=s.replace('proto-dom','')
    def exp(pre,a,b,w=0): return {f'{pre}{i}' for i in range(int(a),int(b)+1)}
    for m in re.finditer(r'릴리스 점검 R(\d+)~R(\d+)',s): out|=exp('점검R',m[1],m[2])
    for m in re.finditer(r'병합 시험 (#[\d#b~, ]+)',s):
        for x in re.finditer(r'#(\d+b?)(?:~#(\d+))?',m[1]): out|=exp('병합#',x[1],x[2]) if x[2] else {'병합#'+x[1]}
    for m in re.finditer(r'릴리스 점검 R(\d+)',s): out.add('점검R'+m[1])
    s=re.sub(r'릴리스 점검 R\d+(~R\d+)?','',s)
    for m in re.finditer(r'병합 시험 #(\d+b?)',s): out.add('병합#'+m[1])
    s=re.sub(r'병합 시험 #\d+b?','',s)
    for m in re.finditer(r'(?:팩 )V(\d+)(?:~V(\d+))?',s): out|=exp('팩V',m[1],m[2] or m[1])
    s=re.sub(r'팩 V\d+(~V\d+)?','',s)
    for m in re.finditer(r'V-[abc]',s): out.add(m[0])
    for m in re.finditer(r'공백-([a-z]+)((?:, [a-z]{1,2}(?![a-z]))*)',s):
        out.add('공백-'+m[1]); out|={'공백-'+x for x in re.findall(r'[a-z]+',m[2])}
    for m in re.finditer(r'(?<![A-Za-z가-힣/\-\d])(ER|X|R|S|P|D|H|CM|RD|IN|AU|SV|N|ST|SH|CL|M|T|PL|SC|CH|B)(\d+)(?:~(?:\1)?(\d+))?(?![\d\-])',s): out|=exp(m[1],m[2],m[3] or m[2])
    return out
err=0
def E(*a):
    global err; err+=1; print('ERR',*a)
# table A
A={}
for l in sec(tr,'\n## 2. ','\n## 3. ').split('\n'):
    m=re.match(r'\| ('+REQ+r') \|',l)
    if m: A[m[1]]=cells(l)
print('tableA',len(A),'FR',len(FR),'NFR',len(NFR))
for k,c in FR.items():
    a,b=toks(c[3]),toks(A[k][5])
    if a!=b: E('testdiff',k,'prd-only',a-b,'A-only',b-a)
    crit=set(re.findall(r'\((\d)\)',' '.join(re.findall(r'(?:^|<br>)\(\d\)',c[2])))); v=set()
    for m in re.finditer(r'\((\d)\)(?:~\((\d)\))?',c[3]): v|=set(map(str,range(int(m[1]),int(m[2] or m[1])+1)))
    if crit-v: E('crit',k,crit-v)
nrows=0
for k,t in NFR.items():
    a=set()
    tab=[]; on=0
    for l in t.split('\n'):
        if l.startswith('| 항목 | 합격 기준'): on=1; continue
        if on and not l.startswith('|'): on=0
        if on and not l.startswith('|---'): tab.append(cells(l))
    for c in tab:
        nrows+=1; x=toks(c[2]); a|=x
        if not x and '기록' not in c[2]: E('NFR no test',k,c[0],'|',c[2])
    b=toks(A[k][5])
    if a!=b: E('testdiff',k,'prd-only',a-b,'A-only',b-a)
print('NFR rows',nrows)
# gaps
gaps={}
for l in sec(tr,'\n## 6. ','\n## 7. ').split('\n'):
    m=re.match(r'\| (공백-[a-z]+) \|',l)
    if m: gaps[m[1]]=cells(l)
cards={}
for part in re.split(r'\n### (?=C-\d\d )',sec(gd,'\n## 5. ','\n## 6. '))[1:]:
    cards[part[:4]]={cells(l)[0]:' | '.join(cells(l)[1:]) for l in part.split('\n') if l.startswith('|')}
_c13=sec(gd,'\n### C-13 ','\n### C-14 ')
cards['C-13']['먼저 쓸 실패 시험']+=' '+' '.join(l for l in _c13.split('\n') if re.match(r'\| 13[abc] \|',l))+' '+_c13.split('완료 관찰')[0][-400:]
print('gaps',len(gaps),'cards',len(cards))
miss=[c for c in cards if '담당' not in cards[c]]
if miss: E('no 담당',miss)
for g,c in gaps.items():
    reqs=set(re.findall(REQ,c[1])); cs=set(re.findall(r'C-\d\d',c[4]))
    for q in reqs:
        src=FR[q][3] if q in FR else NFR[q]
        if g!='공백-d' and g not in toks(src): E('gap not in PRD',g,q)
    for x in cs:
        if g!='공백-d' and g not in toks(cards[x]['먼저 쓸 실패 시험']) and '(판 =' not in c[4]: E('gap not in card',g,x)
for x,c in cards.items():
    rel=set(re.findall(REQ,c['관련 ID']))
    need=set()
    for g in toks(c['먼저 쓸 실패 시험']):
        if g.startswith('공백') :
            if g not in gaps: E('undefined gap',g,x); continue
            need|=set(re.findall(REQ,gaps[g][1]))
            if x not in gaps[g][4]: E('card not in gap row',g,x)
    if need-rel: E('card IDs missing',x,sorted(need-rel))
# all PRD tests in cards/4.5
allc=set()
for c in cards.values(): allc|=toks(c['먼저 쓸 실패 시험'].replace('V1~V10','팩 V1~V10').replace('V9','팩 V9'))
allc|=toks(sec(gd,'\n### 4.5','\n### 4.6') if '### 4.6' in gd else sec(gd,'\n### 4.5','\n## 5.'))
x=set()
for c in FR.values(): x|=toks(c[3])
for t in NFR.values():
    for l in t.split('\n'):
        if l.startswith('|') and len(cells(l))==5: x|=toks(cells(l)[2])
print('PRD tests not in cards',sorted(x-allc))
# ADR
for n in range(101,106):
    f=[y for y in os.listdir(B+'adr') if f'ADR-{n}' in y][0]; t=R('adr/'+f)
    a=set(re.findall(REQ,sec(t,'\n## 7. ','\n## 8. '))); b={k for k,c in A.items() if f'ADR-{n}' in c[4]}
    if a!=b: E('adr',n,a^b)
# decisions
DB={}
for l in (sec(tr,'\n## 3. ','\n### 3.8')+sec(tr,'\n### 3.9','\n## 4. ')).split('\n'):
    m=re.match(r'\| (D17/(?:#\d+|K4~|주 4 h)|D\d+(?:-\d+)?(?:/[A-Z]+-?\d+)?(?: 머리)?) \|',l)
    if m: DB[m[1].replace('K4(a)','K4~')]=cells(l)
print('decisions',len(DB),'none',sum('요구 없음' in c[2] for c in DB.values()))
DEC=r'D17/(?:#\d+|K4~|주 4 h)|D\d+(?:-\d+)?(?:/[A-Z]+-?\d+)?'
pd={k:set(re.findall(DEC,re.sub(r'(?<!K4)\([^)]*\)|\. D14-3/MR-08 =.*','',c[5]))) for k,c in FR.items()}
for k in A:
    a=set(re.findall(DEC,re.sub(r'(?<!K4)\([^)]*\)|\. D14-3/MR-08 =.*|직접 결정 없음.*','',A[k][3])))
    b={d for d,c in DB.items() if k in re.findall(REQ,c[2])}
    if a!=b: E('dec A/B',k,a^b)
    if k in FR: p=pd[k]
    else:
        m=re.search(r'### '+k+r' .*?\n\n결정: (.*)',prd); p=set(re.findall(DEC,re.sub(r'(?<!K4)\([^)]*\)|\. (정의|\*\*).*','',m[1]))) if m and '직접 결정 없음' not in m[1] else set()
    if p!=a: E('dec PRD/A',k,p^a)
# defined ids
OI={};DX={};OA={};MD={}
for l in oi.split('\n'):
    m=re.match(r'\| (OI-\d{3}|DX-\d\d|OA-\d\d) \|',l)
    if m and len(cells(l))>=7: {'OI':OI,'DX':DX,'OA':OA}[m[1][:2]][m[1]]=cells(l)
for l in sec(oi,'\n## 2. ','\n## 3. ').split('\n'):
    m=re.match(r'\| (\d+) \|',l)
    if m: MD[int(m[1])]=cells(l)
docs=['_correction-log.md','PRD.md','dev-guide.md','traceability.md','open-issues.md','glossary.md','_summary.md','_scorecard.md']+['adr/'+x for x in os.listdir(B+'adr')]
links=0
for d in docs:
    t=R(d)
    for m in set(re.findall(r'OI-\d{3}',t))-set(OI): E('undef',d,m)
    for m in set(re.findall(r'DX-\d\d',t))-set(DX): E('undef',d,m)
    for m in set(re.findall(r'OA-\d\d',t))-set(OA): E('undef',d,m)
    for m in set(re.findall(REQ,t.replace('3팀/CON-04','')))-set(A): E('undef',d,m)
    for m in set(re.findall(r'공백-[a-z]+',t))-set(gaps)-{'공백-x'}: E('undef gap',d,m)
    for u in re.findall(r'\]\(([^)]+)\)',t)+re.findall(r'^\[[^\]]+\]: (\S+)',t,re.M):
        if u.startswith('http'): continue
        links+=1
        if not os.path.exists(os.path.normpath(os.path.join(B,os.path.dirname(d),u.split('#')[0]))): E('link',d,u)
    defs=set(re.findall(r'^\[([^\]]+)\]: ',t,re.M))
    for m in set(re.findall(r'\]\[([^\]]+)\]',t))-defs: E('ref',d,m)
    # column counts, headings
    L=t.split('\n')
    for i,l in enumerate(L):
        if re.match(r'\|[\s:|-]+\|$',l):
            n=l.count('|'); j=i-1
            while j<len(L) and L[j].startswith('|'):
                if len(re.findall(r'(?<!\\)\|',re.sub(r'`[^`]*`','',L[j])))!=n: E('cols',d,j+1)
                j+=1
    prev=None
    nums=[m for m in re.findall(r'^## (\d+)\. ',t,re.M)]
    if nums!=[str(i+1) for i in range(len(nums))]: E('chap',d,nums)
    sub={}
    for m in re.finditer(r'^### (\d+)\.(\d+) ',t,re.M): sub.setdefault(m[1],[]).append(int(m[2]))
    for k,v in sub.items():
        if v!=list(range(1,len(v)+1)): E('sub',d,k,v)
print('links',links,'OI',len(OI),'DX',len(DX),'OA',len(OA),'MD',len(MD))
from collections import Counter
print(Counter(c[-1] for c in OI.values()))
und=re.search(r'- 미결 (\d+)건: (.*)',oi); w=set(re.findall(r'DX-\d\d',und[2])); und2={k for k,c in DX.items() if c[4].startswith('미결')}
print('DX 미결',und[1],len(w),len(und2),w^und2)
pw={k for k,c in DX.items() if '확인 대기' in c[4]}; print('확인 대기',sorted(pw),'rest',len(DX)-len(w|pw))
# deadlines: due date per row. 시작일 = 계산 도구 출력 [2] 의 시험 작성과 구현 중 빠른 날 (C-17 = 빌드 시작일)
so=open(B+'tools/schedule-output.txt',encoding='utf-8').read()
P2=[l.split(' | ') for l in sec(so,'\n[2]','\n[3]').split('\n')[2:] if l.count(' | ')==4]
start={c[0]:c[2] if c[0]=='C-17' or c[1]=='-' else min(c[1],c[2]) for c in P2 if c[0].startswith('C-')}
pl={c[0]:c for c in P2}; start['C-13']=pl['13a'][1]; start['C-15']=start['C-14']; start['C-21']=pl['C-17'][2]
start['C-11']=pl['C-20'][1]  # C-11 = 보안 승인 뒤, 개발 가이드 1.6 의 2027-02-19
start={k:'2027-'+v for k,v in start.items()}
end={c[0]:'2027-'+c[3] for c in P2 if c[0].startswith('C-')}; end['C-13']='2027-'+pl['13c'][3]; end['C-15']=end['C-14']
rel={x:set(re.findall(REQ,c['관련 ID'])) for x,c in cards.items()}
G3={'C-12','C-19'}
def due(c,i):
    s=c[i]
    m=re.search(r'착수 전 답 (\d{4}-\d\d-\d\d)',s)
    if m: return m[1],'답'
    m=re.search(r'실측 마감 (\d{4}-\d\d-\d\d)',s)
    if m: return m[1],'실측'  # 카드가 만드는 결과 → 카드 종료일과 비교
    ds=re.findall(r'\d{4}-\d\d-\d\d',re.sub(r'\([^()]*\)','',s)) 
    ds=ds or re.findall(r'\d{4}-\d\d-\d\d',s)
    return (max(ds) if ds else None),'단일'
def expand(s):
    cs=set(re.findall(r'C-\d\d',s))
    for m in re.finditer(r'C-(\d\d)~C-(\d\d)',s): cs|={f'C-{i:02d}' for i in range(int(m[1]),int(m[2])+1)}
    return cs
late=[];n=0;latereq=[]
for ids,di,bi in ((OI,3,4),(DX,5,6)):
    for k,c in ids.items():
        b=c[bi]; d,kind=due(c,di)
        if not d: continue
        n+=1; direct=(expand(b)-G3)
        req=set(re.findall(REQ,b))
        der={x for x in rel if x in start and (rel[x]&req) and x not in direct}
        for x in sorted(direct):
            lim=end.get(x,start.get(x)) if kind=='실측' else start.get(x)
            if lim and d>lim: late.append((k,d,x,start[x],kind))
        z=[(start[x],x) for x in der if d>start[x]]
        if z: latereq.append((k,d,min(z),sorted(req),sorted(direct),kind))
print('deadline rows',n,'late direct',late)
EXC={'가':'OI-009 OI-012 OI-018 OI-030 OI-037 OI-038 OI-040 OI-043 OI-057 OI-058 OI-059 OI-119 OI-127','나':'OI-066 OI-069 OI-070 OI-087 OI-090 OI-091 OI-092 OI-096 OI-097 OI-098 OI-099 OI-100 OI-101 OI-104 DX-51','다':'OI-079 OI-114 OI-116 OI-117 OI-133 OI-134 OI-143 OI-150 OI-153','라':'OI-023 OI-032 OI-042 OI-148'}
ex={x for v in EXC.values() for x in v.split()}; lr={z[0] for z in latereq}
print('derived late',len(lr),'unexplained',lr-ex,'stale exc',ex-lr,{k:len(v.split()) for k,v in EXC.items()})
if late: E('late')
if lr-ex: E('late req')

fz=[k for k,v in OI.items() if v[-1] in('동결 차단','착수 차단')]
s5=sec(gd,'\n## 5. ','\n## 6. ')
nl=[k for k in fz if k not in s5 and not expand(OI[k][4])]
print('차단 OI',len(fz),'카드 미연결',[(k,OI[k][4]) for k in nl])
for d in docs:
    t=R(d)
    for i,l in enumerate(t.split('\n'),1):
        for m in re.finditer('동결본',l): print('동결본',d,i,l[:110])
cl={k for k,v in OI.items() if v[-1]=='해소'}|{k for k,v in DX.items() if v[4].startswith('해소')}
for d in docs[1:]:
    if d in('_summary.md',): t=R(d).split('## 검수 1회차')[0]
    else: t=R(d)
    for i,l in enumerate(t.split('\n'),1):
        for m in re.finditer(r'(잠정|미결|대기|메인 결정 필요)[^|.]{0,25}?((?:OI-\d{3}|DX-\d\d))',l):
            if m[2] in cl: print('stale?',d,i,m[0])
for d in docs:
    for m in re.finditer(r'.{25}(승인됨|승인 완료|H1 통과|H2 통과).{20}',R(d)): print('appr?',d,m[0])
# ---- 0.5 에서 더한 검사: D18, 시작과 동결 조건, 일정 표, 남은 옛 규칙
st=sec(prd,'E0 1차 시작 조건 8행 (정본','군별 파일')
rows=[cells(l) for l in st.split('\n') if re.match(r'\| \d \|',l)]
ids={x for c in rows for x in re.findall(r'OI-\d{3}|OA-\d\d',c[5])}
out=[l for l in s5.split('\n') if l.startswith('| E0 1차 첫 참가자 전')][0]
oid=set(re.findall(r'OI-\d{3}|OA-\d\d',out))
if len(rows)!=8 or ids!=oid: E('시작 조건',len(rows),ids^oid)
d22={c[0] for c in rows if '03-09' in c[4]}; g7=[l for l in gd.split('\n') if l.startswith('| 7b |')][0]
if d22!=set(re.findall(r'\d',g7.split('조건 1,')[1].split('|')[0]))|{'1'}: E('03-09 확인 행',d22)
fr=[l for l in sec(gd,'동결 선행 기록 8행','기록 8 의 9종').split('\n') if re.match(r'\| \d \|',l)]
fo=[l for l in s5.split('\n') if l.startswith('| C-17 전 동결 선행')][0]
a={x for l in fr for x in re.findall(r'OI-\d{3}',l)}; b=set(re.findall(r'OI-\d{3}',fo))
if len(fr)!=8 or a!=b: E('동결 선행',len(fr),a^b)
# ---- 0.6 에서 더한 검사: 법률 확인 9종, 조건 6 확인일, 옛 7행 표기
KX=r'K-[WD]\d\d'; k8=set(re.findall(r'^\| ('+KX+r') \|',sec(gd,'기록 8 의 9종','### C-18'),re.M))
k7=set(re.findall(KX,[l for l in gd.split('\n') if l.startswith('| 7 | 2027-03-09')][0]))
if len(k8)!=9 or k8!=k7: E('법률 확인',len(k8),k8^k7)
W6='03-09, 시험용 경로에서 미수령이면 03-10 첫 참가자 전 재확인. 그때도 없으면 시작 0'
w6=[c[4] for c in rows if c[0]=='6']+[l for l in gd.split('\n') if re.match(r'\| (7b|8a|10) \| 2027',l)]
if len(w6)!=4 or any(W6 not in x for x in w6): E('조건 6 확인일',len(w6))
print('법률 확인',len(k8),'조건 6 문구',len(w6))
print('시작 조건',len(rows),'동결 선행',len(fr),'D18',sum(k.startswith('D18') for k in DB))
z=lambda s:re.sub(r'\*|2027-','',s).strip()
# 3.4 날짜표 = 출력 [2]
g34=[[z(v) for v in cells(l)] for l in sec(gd,'\n### 3.4 ','\n사람 수 가정').split('\n') if l.startswith('|') and re.search(r'\d\d-\d\d',l)]
if len(g34)!=22 or g34!=P2: E('3.4 표',len(g34),[x for x in g34 if x not in P2])
# 6.1 착수 지연 표 = 출력 [8]
s8=[l.split(' | ') for l in sec(so,'\n[8]','\n[9]').split('\n') if re.match(r'\d \|',l)]
t6=[[z(v) for v in cells(l)] for l in sec(gd,'착수만 늦은 경우 [계산','\n- ').split('\n') if re.match(r'\| \d \|',l)]
w8=[]
for x in s8:
    m=re.match(r'(\S+) 예비 (\S+)',x[2]); w8.append([z(v) for v in (x[0],x[1],m[1],m[2],x[9],x[10],x[11],x[12],x[8][:5])])
if len(t6)!=6 or t6!=w8: E('6.1 표',[(a,b) for a,b in zip(t6,w8) if a!=b],len(t6))
# 6.3 표 2개 = 출력 [9]
P={}
for l in sec(so,'\n[9]','\n[10]').split('\n'):
    c=l.split(' | ')
    if len(c)>5 and c[1].isdigit(): P[c[0],int(c[1])]=c
ids9=lambda s:[y for k in re.findall(r'[CO]-\d\d',s) for y in (['13a','13b','13c'] if k=='C-13' else [k])]
n5=0; seen={'d':set(),'k':set()}
for l in sec(gd,'카드 1장만 늦을 때의 구현 종료일 [계산','- 굵은 날짜').split('\n'):
    c=cells(l)
    if len(c)!=7 or not ids9(c[0]): continue
    for k in ids9(c[0]):
        seen['d'].add(k)
        for x in range(1,6):
            n5+=1; w=P[k,x][3 if c[1]=='없음' else 4][:5]
            if w!=z(c[1+x]) or ('**' in c[1+x])!=(w>'03-09'): E('6.3 표',k,x,w,c[1+x])
for l in sec(gd,'카드 1장만 늦을 때의 2027-02-24 완료 수','- 굵은 수').split('\n'):
    c=cells(l)
    if len(c)!=6 or not ids9(c[0]): continue
    for k in ids9(c[0]):
        seen['k'].add(k)
        for x in range(1,6):
            n5+=1; v=P[k,x][5].split(', '); w=v['규칙대로' in c[0]]
            if w!=z(c[x]) or ('축소' not in c[0] and '규칙대로' not in c[0] and v[0]!=v[1]): E('K4 표',k,x,v,c[x])
for k,v in seen.items():
    if v!={a for a,_ in P}: E('6.3 빠진 카드',k,{a for a,_ in P}^v)
# C-21 가장 늦은 시작 = 출력 [13]
a=[[z(v) for v in cells(l)] for l in sec(gd,'가장 늦은 시작일 (2027-03-09','\n- ').split('\n') if re.search(r'\d\d-\d\d \|$',l)]
b=[l.split(' | ') for l in sec(so,'\n[13]','\n[14]').split('\n') if re.search(r'\| \d\d-\d\d$',l)]
if len(a)!=5 or a!=b: E('C-21 표',a,b)
print('일정 표 대조: 3.4',len(g34),'행, 6.1',len(t6),'행, 6.3',n5,'칸, C-21',len(a),'행')
# ---- 0.7 에서 더한 검사: 저장된 출력의 재현, 등재값, 옛 일정의 재등장, 승인 표기
try:
    run=subprocess.run(['node',B+'tools/schedule.mjs'],capture_output=True,encoding='utf-8')
    if run.returncode or run.stdout.replace('\r\n','\n').strip()!=so.replace('\r\n','\n').strip(): E('schedule-output.txt 가 새 실행과 다름',run.stderr[:200])
    else: print('계산 도구 재실행 = 저장된 출력')
except OSError: E('node 실행 불가, 출력 재현 확인 못 함')
bv=open(B+'../00_foundation/baseline-values.md',encoding='utf-8').read()
REG={'구현 종료':'2027-03-09','동결':'2027-03-10','E0 1차 종료':'2027-03-23|~ (?:2027-)?03-23','필증':'2027-03-30','G2 종료':'2027-04-12','제출':'2027-04-13','K4(a)':'2027-02-24','K6P(a)':'2027-04-20','K6':'2027-05-13','K7, K8':'2027-07-13','K9b':'2027-08-12','K9':'2027-11-12','제출 한계':'2027-05-01','작업일':'24작업일','K4(a) 일수':'16작업일','최대 시간':r'40\.10'}
for k,v in REG.items():
    for n,t in(('기준값',bv),('PRD',prd),('개발 가이드',gd)):
        if n=='개발 가이드' and k in('K6P(a)','K6','K7, K8','K9b','K9','제출 한계'): continue
        if not re.search(v,t): E('등재값 없음',n,k,v)
# 활성 문장 = 변경 이력, "이력" 표시 줄, "가 대체**" 로 표시한 결정 행, 지난 검수 회차를 뺀 나머지.
# 일정 범위표의 낮음, 높음 행은 옛 날짜와 같은 값이 나올 수 있어 제외
def active(d):
    t=R(d)
    if d=='_summary.md': t=re.sub(r'\n## 검수 1회차.*',lambda m:'\n'*m[0].count('\n'),t,flags=re.S)
    if d in('_correction-log.md','_checklist.md'): return []
    out=[];h=''
    for i,l in enumerate(t.split('\n'),1):
        if l.startswith('#'): h=l
        if '이력' in h or re.search(r'이력|가 대체\*\*|^\| (?:낮음|높음) \|',l): continue
        out.append((i,l))
    return out
Y=r'(?:2027-)?'; N=r'[^\d<>|]{0,14}'
OLD=[(r'구현 종료|K4\(b\)|K4b','02-22'),(r'(?<!재)동결(?!일 이동)|GCRB 신청|등급 신청|E0 1차(?: 시작)?|첫 참가자','02-23'),(r'E0 1차[^|]{0,30}(?:종료|~)|1차 종료','03-09'),(r'필증','03-16'),(r'G2 종료|G2[^|]{0,30}~|H2','03-29'),(r'Poki 제출|제출일|G3 시작|제출 =|G3[^|]{0,20}관문,','03-30'),(r'K4\(a\)[^|]{0,20}','02-(?:16|08)'),(r'K5 판정','03-(?:12|19)'),(r'K6P\(a\)','04-06'),(r'K6','04-29'),(r'K7|K8','06-29'),(r'K9b','07-29'),(r'K9','10-29'),(r'제작업 등록|등록증','02-1[23]'),(r'회원 가입','02-18'),(r'면제(?: 확인)?','02-(?:05|09)'),(r'시험용(?: 확인)?(?: 신청)?','02-16'),(r'O-07|동결 후보 플레이','02-18'),(r'보안 승인[^|]{0,20}','02-11')]
# 어느 역할로도 새 일정에 없는 옛 날짜
DEAD=r'2027-(?:02-13|02-23|03-29|04-06|04-26|04-29|05-30|06-29|07-29|10-29)'
WORD=r'1[34]작업일|(?<!\d)10작업일에|예비 1일|예비 2일|달력일 22일|구현 가능 기간 ?= ?22|H1[^|.,]{0,12}(?:미요청|대기)|H1 (?:요청|승인) 전|기준값 v5 (?:와|↔)|D1~D18(?!\d)|39\.10|38\.60 h|85\.15'
nact=0
for d in docs:
    for i,l in active(d):
        nact+=1
        for a,b in OLD:
            if b=='03-30' and '필증' in l: continue  # 필증의 새 날짜 = 03-30
            if re.search(f'(?:{a}){N}{Y}{b}(?!\\d)',l) or re.search(f'(?<![\\d~])(?<!~ ){Y}{b}(?!\\d)(?: \\| ?| ){{1,2}}\\**(?:{a})',l): E('옛 일정',d,i,a[:20],b,l[:140])
        for m in re.finditer(DEAD,l): E('옛 날짜',d,i,m[0],l[max(0,m.start()-50):m.end()+30])
        for m in re.finditer(WORD,l): E('옛 값',d,i,m[0],l[max(0,m.start()-50):m.end()+30])
print('옛 일정 검사',nact,'줄')
# H1 만 승인. 나머지 승인은 대기로 남아야 함
OK=lambda k:OA[k][6]
if '완료' not in OK('OA-18') or 'D20' not in OK('OA-18'): E('OA-18 완료 표기 없음')
for k in('OA-03','OA-20'):
    if '대기' not in OK(k): E('승인 대기 표기 없음',k,OK(k))
for d in docs:
    for i,l in active(d):
        if re.search(r'(?:보안 승인|원격 SDK|Poki 업로드|지출|차단급[^|.]{0,10}|H2)[^|.,]{0,10}(?:승인됨|승인 완료|= ?\**(?:승인|완료)\**(?:[ ,.|(]|$)|수용 완료)',l): E('승인 표기',d,i,l[:140])
for d in docs[1:]:
    t=R(d); t=t.split('## 검수 1회차')[0] if d=='_summary.md' else t
    for i,l in enumerate(t.split('\n'),1):
        if re.search(r'≥ ?5(작업일)? ?= ?동결|5(작업)?일 이상|63 h|CM1~CM10|D1~D17\b|시작 조건 (표 )?7행|선행 기록 [67]행',l) and not re.search(r'대체|원문|\| 0\.\d',l): E('옛 규칙',d,i,l[:90])
print('ERRORS',err)
