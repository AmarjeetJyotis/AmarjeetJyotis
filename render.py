from PIL import Image, ImageDraw, ImageFont, ImageOps
from functools import lru_cache
from math import sin,pi
import os,json,urllib.request,random,io
from collections import Counter
from multiprocessing import Pool
user='AmarjeetJyotis'
avatar=Image.open('assets/portrait.png').convert('L')
colors='081509 102412 103820 10532b 197735 24ae39 34d545 4cf552 a5fbb0 f0faf1 92ae9b 547360 0d1117 2580ec d2eeff ff942a'.split()
pal=bytes.fromhex(''.join(colors)).ljust(768,b'\0')
def canvas(w,h,b=0):
 a=Image.new('P',(w,h),b);a.putpalette(pal);return a
@lru_cache(None)
def font(s,b):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono'+('-Bold' if b else '')+'.ttf',s)
def txt(x,y,v,s=19,c=9,b=True):
 d.text((x,y),str(v),font=font(s,b),fill=c,anchor='lt')
def box(x,y,w,h,c):
 d.rectangle((x,y,x+w-1,y+h-1),fill=c)
def title(x,y,v,sub=''):
 for i in range(6):box(x+i%3*10,y+i//3*10,8,8,3+(i+t//3)%5)
 txt(x+42,y-1,v,23);txt(x+55+len(v)*14,y+3,sub,15,10,False)
def mask(v):
 m=Image.new('1',(100,13));ImageDraw.Draw(m).text((0,0),v,font=font(12,True),fill=1,anchor='lt')
 return m.crop(m.getbbox())
name=mask('Amarjeet Kumar')
def hero():
 phase=t/25
 # Fade from left to right, then reveal the portrait from the centre.
 def fade(x):
  return min(1,max(0,1-(phase-0.8-1.25*x)*3))
 def ease(z):return max(0,min(1,z))
 for x in range(64):
  for y in range(64):
   val=avatar.getpixel((x,y))
   light=sin(x*.12+y*.07-phase*2)
   radius=((x-32)**2+(y-32)**2)**.5
   visibility=max(fade(x/180),ease((phase-2.24-radius*.021)*4))
   c=1+int((val/31+.6*light)*visibility) if val else 1
   box(28+x*5,25+y*5,4,4,min(8,max(0,c if visibility else 0)))
 for x in range(name.width):
  u=x/name.width
  for y in range(name.height):
   seed=((x*137+y*313+x*y*17)%101)/101
   reveal=ease((phase-2.32-1.13*u-seed*.24)*5)
   settle=ease((phase-3.36-1.22*u-seed*.24)*4)
   glitter=(sin(x*27+y*7+phase*13)+1)*.5
   ink=5.75+1.42*sin(x*.096-phase*2.2)
   final=ink if name.getpixel((x,y)) else 1
   value=max(final*fade(.32+u*.68),reveal*((1-settle)*(1+6*glitter**4)+settle*final))
   box(398+x*7,97+y*7,6,6,int(value+.5))
 if phase<1.28 or phase>2.7:txt(398,54,'~/AmarjeetJyotis $ whoami',17,10,False)
 if phase<1.8 or phase>3.7:
  txt(951,191,'Less',13,10)
  for i in range(5):box(996+i*15,191,12,12,2+i)
  txt(1080,191,'More',13,10)
 if phase<1.54 or phase>3.08:txt(398,231,'Software Engineer | Cloud & DevOps',30)
 if phase<1.74 or phase>3.24:txt(398,285,'India',20,10,False)
 if phase<1.94 or phase>3.44:txt(398,326,'@AmarjeetJyotis',18,6)
import datetime as dt, math
from pathlib import Path
projects=[
 ('Cake Delight','Cake-Delight-A-Cloud-Native-Cake-Ordering-Platform','Cake ordering with Spring Boot and RabbitMQ.','Java'),
 ('Smart Contact Form','Smart-Contact-Form-Automation','Automates form entry with Selenium and AI.','Python'),
 ('AI Rubik’s Cube Solver','Ai-Rubiks-Cube-Solver','Predicts cube moves using a neural network.','Python'),
 ('Employee Management','Employee-Management-Microservice-using-SpringBoot','A Spring Boot service for employee records.','Java')]
def fetch():
 token=os.getenv('PROFILE_TOKEN')
 if not token:return None
 q="""query($login:String!,$cursor:String){user(login:$login){
 contributionsCollection{totalCommitContributions totalIssueContributions totalPullRequestContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
 repositories(first:100,after:$cursor,privacy:PUBLIC,ownerAffiliations:[OWNER],isFork:false){
 pageInfo{hasNextPage endCursor} nodes{name stargazerCount primaryLanguage{name}}}
 }}"""
 nodes=[];cursor=None
 while True:
  req=urllib.request.Request('https://api.github.com/graphql',json.dumps(dict(query=q,variables=dict(login=user,cursor=cursor))).encode(),{'Authorization':'Bearer '+token,'Content-Type':'application/json'})
  with urllib.request.urlopen(req,timeout=40) as r: result=json.load(r)
  if result.get('errors'):raise ValueError(result['errors'])
  u=result['data']['user'];repos=u['repositories'];nodes+=repos['nodes']
  if not repos['pageInfo']['hasNextPage']:break
  cursor=repos['pageInfo']['endCursor']
 return u['contributionsCollection'],nodes
def prepare(payload):
 global values,langs,stars,weeks,days,total,run,best,last,end,live
 live=bool(payload)
 if live:
  c,nodes=payload
  stars={r['name'].lower():r['stargazerCount'] for r in nodes}
  values=[c['total'+k+'Contributions'] for k in ['Commit','PullRequest','Issue']]+[sum(stars.values()),len(nodes)]
  langs=Counter((r['primaryLanguage'] or {'name':'Other'})['name'] for r in nodes)
  weeks=[[ (dt.date.fromisoformat(a['date']),a['contributionCount']) for a in w['contributionDays']] for w in c['contributionCalendar']['weeks']]
  total=c['contributionCalendar']['totalContributions']
 else:
  stars={};values=[None]*5;langs=Counter(Java=2,Python=2)
  weeks=[[(dt.date(2025,12,21)+dt.timedelta(days=i*7+j),0) for j in range(7)] for i in range(53)]
  total='—'
 days=sum(weeks,[]);run=best=0;end=-1
 last=len(days)-1-int(not days[-1][1])
 for j,(_,v) in enumerate(days):
  if j>last:break
  run=run+1 if v else 0
  if run>best:best,end=run,j
def right(x,y,v,s=16,c=10):txt(x-round(font(s,True).getlength(str(v))),y,v,s,c)
def about():
 title(32,32,'About','git log --graph')
 d.rounded_rectangle((22,70,1128,318),10,outline=1,width=2)
 txt(44,94,'$ git log --graph --oneline --decorate',17,10)
 rows=[('career','(HEAD -> main)  Aspiring Software Engineer','now'),('skills','Java, Spring Boot, REST APIs, Docker','backend'),('focus','Cloud Engineering & DevOps','AWS'),('study','B.E. Computer Science | Chandigarh University','2025')]
 for i,(key,v,tag) in enumerate(rows):
  y=145+i*49
  if i<3:box(55,y,3,55,4)
  n=t-5-i*5
  if t>=5 and n<0:continue
  box(48,y-2,17,17,7 if not i else 5)
  col=[2,4,10,9][min(3,n)] if n>=0 else 9
  txt(83,y,key,17,5)
  if i==0:
   txt(171,y,'(HEAD -> main)',17,6);txt(334,y,v[16:],18,col)
  else:txt(171,y,v,18,col)
  right(1099,y,tag,15)
def stats():
 box(567,0,16,360,12)
 title(26,30,'Stats','last 12 months' if live else 'awaiting GitHub sync')
 title(609,30,'Languages','by repository' if live else 'featured projects')
 for j in range(65):box(20+8*j,288,6,6,2)
 for i,(label,v) in enumerate(zip(['Commits','PRs','Issues','Stars','Repos'],values)):
  x=43+i*105
  h=round(9*math.log1p(v or 0)/math.log1p(max([n or 0 for n in values]+[1])))
  n=h if t<5 else min(h,max(0,t-5-i*2))
  for j in range(n):
   for k in range(3):box(x+18*k,266-j*18,15,15,2+round(5*j/max(1,h-1)))
  if not live:
   for j in range([7,5,2,9,4][i]):
    for k in range(3):d.rectangle((x+k*18,266-j*18,x+k*18+14,280-j*18),outline=2)
  txt(x-4,239-18*(n if live else [7,5,2,9,4][i]),f'{v:,}' if live else '—',19)
  txt(x-5,304,label,15,10)
 txt(201,337,'log scale' if live else 'preview',13,11)
 top=langs.most_common(5);count=sum(langs.values()) or 1
 if len(langs)>5:top[4]=('Other',count-sum(v for _,v in top[:4]))
 levels=[];cum=0
 for i,(key,n) in enumerate(top):
  cum+=n;col=[7,5,4,3,10][i]
  levels.extend([col]*(round(100*cum/count)-len(levels)))
  box(866,87+i*39,16,16,col);txt(892,87+i*39,key[:15],16)
  right(1123,87+i*39,f'{n/count:.0%}',16,9)
 for j in range(100):
  x,y=j%10,j//10
  if t<5 or (t-5)*5>j:box(611+x*22,77+y*22,19,19,(levels+[1]*100)[j])
 txt(611,332,'1 square ~ 1%',14,10)
def heat():
 title(32,32,'Contributions','last 12 months' if live else 'awaiting GitHub sync')
 for i,k in enumerate(['Mon','Wed','Fri']):txt(55,113+i*27,k,12,10)
 prev=None;idx=0
 for i,w in enumerate(weeks):
  x=85+round(i*13.4)
  if live and w[0][0].month!=prev and i<51:
   txt(x,79,w[0][0].strftime('%b'),12,10);prev=w[0][0].month
  for date,n in w:
   y=101+13*((date.weekday()+1)%7)
   if t<6 or i<=(t-6)*2:
    box(x,y,11,11,min(7,2+n.bit_length()) if n else 1)
    if end-best<idx<=end:d.rectangle((x-1,y-1,x+11,y+11),outline=8)
   idx+=1
 for i in range(14):box(836,78+12*i,4,6,2)
 d.rectangle((86,212,98,224),fill=4,outline=8)
 txt(107,213,'Longest streak',13,10);txt(651,213,'Less',12,10)
 for i in range(5):box(686+15*i,212,12,12,1+i*1 if i<4 else 7)
 txt(765,213,'More',12,10)
 def stamp(i):return days[i][0].strftime('%b %d, %Y')
 def span(n,k):return days[k-n+1][0].strftime('%b %d')+' - '+stamp(k) if n else ''
 for i,(label,v,sub) in enumerate([('Total contributions',total,stamp(0)+' - present'),('Current streak',str(run)+' days',span(run,last)),('Longest streak',str(best)+' days',span(best,end))]):
  y=72+i*72;txt(866,y,label,15,10);txt(866,y+20,v if live else '—',26,5 if i==2 else 9)
  if live:txt(866,y+52,sub,13,10)
 txt(85,251,f'{total:,} contributions in the last year' if live else 'GitHub Actions loads your activity after the first sync.',16)
def heading():
 title(32,35,'Projects','click a card to open it')
 for j in range(26):box(720+15*j,36,12,12,max(1,min(7,1+int((j+sin(t*.3)*3)/4))))
def card(i):
 label,slug,desc,lang=projects[i]
 if 5<=t<7+i:return
 d.rectangle((29,30,46,54),outline=6,width=2);d.line([(29,58),(37,53),(46,55)],fill=6,width=2)
 txt(62,31,label,23)
 for j in range(9):box(507+j%3*12,26+j//3*12,10,10,2+(j+t//4)%6)
 txt(62,65,'github.com/'+user+'/'+slug[:28]+('…' if len(slug)>28 else ''),14,10)
 txt(26,102,desc,18)
 box(26,157,12,12,15 if lang=='Java' else 13);txt(48,157,lang,15,10)
 star=stars.get(slug.lower())
 right(536,157,'★ '+str(star) if star is not None else 'View repo ↗',15)
names=['identity','about','stats','contributions','projects','cake','forms','cube','employee']
sizes=[370,336,360,300,90,192,192,192,192]
def frame(i,k):
 global t,d
 t=k;a=canvas(1150 if i<5 else 566,sizes[i]);d=ImageDraw.Draw(a)
 if i<5:[hero,about,stats,heat,heading][i]()
 else:card(i-5)
 return a
def render(i):
 count,ms,period=[(150,40,11000),(30,70,6100),(30,60,8900),(36,60,7900),(42,90,6500)][min(i,4)]
 frames=[frame(i,k) for k in range(count)]
 lengths=[ms]*count;lengths[-1]+=period-ms*count
 frames[0].save('assets/'+names[i]+'.gif',save_all=True,append_images=frames[1:],duration=lengths,loop=0,optimize=False)
if __name__=='__main__':
 prepare(fetch())
 for i in range(9):render(i)
