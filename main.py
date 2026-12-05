import json,os,urllib.request as U
RF=[(r,2*k+(r&1))for r in range(8)for k in range(4)]
NM=[chr(97+f)+str(r+1)for r,f in RF]
def ix(f,r):return r*4+(f-(r&1))//2
D=[(1,1),(-1,1),(1,-1),(-1,-1)]
ST=[[(d,ix(f+df,r+dr))for d,(df,dr)in enumerate(D)if 0<=f+df<8 and 0<=r+dr<8]for r,f in RF]
JM=[[(d,ix(f+df,r+dr),ix(f+2*df,r+2*dr))for d,(df,dr)in enumerate(D)if 0<=f+2*df<8 and 0<=r+2*dr<8]for r,f in RF]
def vl(p):
 if p=='K':return[175+(3-abs(2*f-7)//2)*2 for r,f in RF]
 return[100+(a:=r if p=='b'else 7-r)*6+(14 if a==6 else 0)for r,f in RF]
VL=[vl('b'),vl('K'),vl('w'),vl('K')]
def gen(bb,side,mode):
 men,kings,foe=(bb[0],bb[1],bb[2]|bb[3])if side==0 else(bb[2],bb[3],bb[0]|bb[1])
 occ=bb[0]|bb[1]|bb[2]|bb[3];out=[];pcs=men|kings
 while pcs:
  lsb=pcs&-pcs;sq=lsb.bit_length()-1;pcs^=lsb
  king=kings>>sq&1;dirs=range(4)if king else range(2*side,2*side+2)
  if mode:
   for d,tgt in ST[sq]:
    if d in dirs and not occ>>tgt&1:
     out.append((sq,tgt,0,1 if not king and(tgt>=28 if side==0 else tgt<4)else 0,(sq,tgt)))
     if mode==2:return out
  else:
   stack=[(sq,occ^lsb,foe,0,(sq,))]
   while stack:
    cur,o2,f2,cap,pth=stack.pop();ext=0
    for d,mid,land in JM[cur]:
     if d in dirs and f2>>mid&1 and not o2>>land&1:
      ext=1;nc=cap|1<<mid
      if not king and(land>=28 if side==0 else land<4):
       out.append((sq,land,nc,1,pth+(land,)))
      else:stack.append((land,o2^(1<<mid),f2^(1<<mid),nc,pth+(land,)))
    if not ext and cap:out.append((sq,cur,cap,0,pth))
 return out
def app(bb,side,mv):
 frm,to,cap,crown,_=mv;bf,bt=1<<frm,1<<to;bb=list(bb);a=side*2
 if bb[a+1]&bf or crown:bb[a+1]=(bb[a+1]&~bf)|bt;bb[a]&=~bf
 else:bb[a]=(bb[a]&~bf)|bt
 bb[2-a]&=~cap;bb[3-a]&=~cap
 return bb
E=10**5;nodes=0;limit=0;TT={};root_best=None;ROOT=None
class A(Exception):pass
def order(mvs,ttm):
 mvs.sort(key=lambda mv:(mv[:4]!=ttm,not mv[2],not mv[3]));return mvs
def search(bb,side,dep,al,be,nc,ply):
 global nodes,root_best
 nodes+=1
 if nodes>limit:raise A
 if nc>=40:return 0
 if dep<=0:
  c=gen(bb,side,0)
  if not c:
   if not gen(bb,side,2):return-E+ply
   s=0
   for i,vals in enumerate(VL):
    x=bb[i]
    while x:
     lsb=x&-x;s+=vals[lsb.bit_length()-1]if i<2 else-vals[lsb.bit_length()-1];x^=lsb
   return s if side==0 else-s
  mvs=order(c,None)
 else:
  key=(bb[0],bb[1],bb[2],bb[3],side);ent=TT.get(key)
  if ent and ent[0]>=dep and ply:return ent[1]
  ttm=ent[2]if ent else None
  mvs=ROOT if ply==0 else order(gen(bb,side,0)or gen(bb,side,1),ttm)
  if not mvs:return-E+ply
 al0=al;best=-E-1;bm=None
 for mv in mvs:
  v=-search(app(bb,side,mv),side^1,dep-1,-be,-al,0 if mv[2]else nc+1,ply+1)
  if v>best:
   best=v;bm=mv
   if ply==0:root_best=mv
   if v>al:
    al=v
    if al>=be:break
 if dep>0 and al0<best<be:TT[key]=(dep,best,bm[:4])
 return best
def choose(bb,side,nc,budget):
 global nodes,limit,TT,root_best,ROOT
 ROOT=gen(bb,side,0)or gen(bb,side,1)
 if len(ROOT)==1:return ROOT[0]
 TT={};nodes=0;limit=budget;best=ROOT[0]
 for dep in range(1,41):
  root_best=None;order(ROOT,best[:4]if dep>1 else None)
  try:v=search(bb,side,dep,-E-1,E+1,nc,0)
  except A:break
  best=root_best or best
  if v>E-1000:break
 return best
def parse(pos):
 p=pos.split()
 bb=[sum(1<<i for i,ch in enumerate(p[0])if ch==c)for c in'bBwW']
 return bb,0 if p[1]=='b'else 1,int(p[2])
def main():
 url=os.environ.get("MAKEFUN_ENV_URL")
 if not url:
  mv=choose(*parse("bbbbbbbbbbbb........wwwwwwwwwwww b 0"),8000)
  print(''.join(NM[s]for s in mv[4]));return
 def post(path,body):
  req=U.Request(url+path,json.dumps(body).encode(),{"content-type":"application/json"})
  with U.urlopen(req)as r:return json.load(r)
 while True:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
   legal=g["legal_moves"]
   if len(legal)==1:ms=legal[0]
   else:
    bd=min(14000,1500+1150*g["level"])
    if g["plies"]>70:bd=bd*11//20
    if g["plies"]>130:bd=bd*7//10
    mv=choose(*parse(g["position"]),bd)
    ms=''.join(NM[s]for s in mv[4])
    if ms not in legal:ms=legal[0]
   g=post("/move",{"game":g["game"],"move":ms})
if __name__=="__main__":main()
