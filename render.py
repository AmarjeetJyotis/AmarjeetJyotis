from PIL import Image, ImageDraw, ImageFont, ImageOps
from functools import lru_cache
from math import sin,pi
import os,json,urllib.request,random,io
from collections import Counter
from multiprocessing import Pool
user='AmarjeetJyotis'
avatar=Image.open('assets/portrait.png').convert('L').resize((40,40),Image.Resampling.LANCZOS)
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
  return min(1,max(0,1-(phase-0.25-1.25*x)*3))
 def ease(z):return max(0,min(1,z))
 for x in range(40):
  for y in range(40):
   val=avatar.getpixel((x,y))
   light=sin(x*.12+y*.07-phase*2)
   radius=((x-20)**2+(y-20)**2)**.5
   visibility=max(fade(x/180),ease((phase-2.03-radius*.033)*4))
   c=1+int((val/29+.6*light)*visibility) if val else 1
   box(28+x*8,25+y*8,7,7,min(8,max(0,c if visibility else 0)))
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
 if phase<1.74 or phase>3.24:
  d.ellipse((399,282,414,297),outline=5,width=2)
  d.line([(400,293),(407,303),(414,293)],fill=5,width=2)
  box(405,288,4,4,6);txt(424,285,'India',20,10,False)
 if phase<1.94 or phase>3.44:txt(398,326,'@AmarjeetJyotis',18,6)
import datetime as dt, math
from pathlib import Path
projects=[
 ('Cake Delight','Cake-Delight-A-Cloud-Native-Cake-Ordering-Platform','Cake orders via Node.js, Express & RabbitMQ.','JavaScript'),
 ('Smart Contact Form','Smart-Contact-Form-Automation','Automates form entry with Selenium and AI.','Python'),
 ('AI Rubik’s Cube Solver','Ai-Rubiks-Cube-Solver','Predicts cube moves using a neural network.','Python'),
 ('Employee Management','Employee-Management-Microservice-using-SpringBoot','A Spring Boot service for employee records.','Java')]
def fetch():
 token=os.getenv('PROFILE_TOKEN')
 if not token:raise RuntimeError('Run the profile workflow on GitHub to fetch account data.')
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
 # The full terminal in README.md is the single source of text.
 lines=Path('README.md').read_text(encoding='utf-8').split('$ git log --graph --oneline --decorate')[1].strip().split('\n\n')[0].splitlines()
 pages=[lines[:4],lines[4:7],lines[7:]]
 page=min(2,t//80)
 rows=pages[page]
 right(1098,94,f'{page+1} / 3',15)
 for i,line in enumerate(rows):
  key,v=line[2:].split(': ',1)
  y=145+i*49
  n=t%80-i*7
  if n<0:continue
  if i<len(rows)-1:box(55,y,3,51,4)
  box(48,y-2,17,17,7 if i==0 else 5)
  col=[2,3,4,11,10,9][min(n,5)]
  txt(83,y,key,18,6)
  txt(273,y,v,20,col)
def stats():
 box(567,0,16,360,12)
 title(26,30,'Stats','last 12 months')
 title(609,30,'Languages','by repository')
 for j in range(65):box(20+8*j,288,6,6,2)
 for i,(label,v) in enumerate(zip(['Commits','PRs','Issues','Stars','Repos'],values)):
  x=43+i*105
  h=round(9*math.log1p(v or 0)/math.log1p(max([n or 0 for n in values]+[1])))
  n=min(h,max(0,(t-i*5)//3))
  for j in range(n):
   for k in range(3):box(x+18*k,266-j*18,15,15,2+round(5*j/max(1,h-1)))
  if n==h:txt(x-4,239-18*n,f'{v:,}',19)
  txt(x-5,304,label,15,10)
 txt(201,337,'log scale',13,11)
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
  if 2*t>j:box(611+x*22,77+y*22,19,19,(levels+[1]*100)[j])
 txt(611,332,'1 square ~ 1%',14,10)
def heat():
 title(32,32,'Contributions','last 12 months')
 for i,k in enumerate(['Mon','Wed','Fri']):txt(55,113+i*27,k,12,10)
 prev=None;idx=0
 for i,w in enumerate(weeks):
  x=85+round(i*13.4)
  if live and w[0][0].month!=prev and i<51:
   txt(x,79,w[0][0].strftime('%b'),12,10);prev=w[0][0].month
  for date,n in w:
   y=101+13*((date.weekday()+1)%7)
   if i<=t or end-best<idx<=end:
    box(x,y,11,11,min(7,2+n.bit_length()) if n else 1)
    if end-best<idx<=end:d.rectangle((x-1,y-1,x+11,y+11),outline=8)
   idx+=1
 for i in range(14):box(836,78+12*i,4,6,2)
 d.rectangle((86,212,98,224),fill=4,outline=8)
 txt(107,213,'Longest streak',13,10);txt(651,213,'Less',12,10)
 for i in range(5):box(686+15*i,212,12,12,[1,3,4,5,7][i])
 txt(765,213,'More',12,10)
 def stamp(i):return days[i][0].strftime('%b %d, %Y')
 def span(n,k):return days[k-n+1][0].strftime('%b %d')+' - '+stamp(k) if n else ''
 for i,(label,v,sub) in enumerate([('Total contributions',total,stamp(0)+' - present'),('Current streak',str(run)+' days',span(run,last)),('Longest streak',str(best)+' days',span(best,end))]):
  y=72+i*72;txt(866,y,label,15,10);txt(866,y+20,v,26,5 if i==2 else 9)
  if live:txt(866,y+52,sub,13,10)
 txt(85,251,f'{total:,} contributions in the last year',16)
def heading():
 title(32,35,'Projects','click a card to open it')
 for j in range(26):box(720+15*j,36,12,12,max(1,min(7,1+int((j+sin(t*.3)*3)/4))))
def card(i):
 label,slug,desc,lang=projects[i]
 if t<3+i:return
 d.rectangle((29,30,46,54),outline=6,width=2);d.line([(29,58),(37,53),(46,55)],fill=6,width=2)
 txt(62,31,label,23)
 for j in range(9):box(507+j%3*12,26+j//3*12,10,10,2+(j+t//4)%6)
 if t<7+i:return
 txt(62,65,'github.com/'+user+'/'+slug[:28]+('…' if len(slug)>28 else ''),14,10)
 if t<11+i:return
 txt(26,102,desc,18)
 if t<15+i:return
 box(26,157,12,12,7 if lang=='JavaScript' else 15 if lang=='Java' else 13);txt(48,157,lang,15,10)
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
names.append('languages')
def render(i):
 # Each graphic loops independently. Use long frame delays during still sections.
 count,ms,period=[(140,40,14000),(240,50,12000),(55,50,11000),
  (55,50,14000),(45,60,10000),*[(28,60,10000)]*4,(58,60,12000)][i]
 def get(k):
  if i==2:return frame(2,k).crop((0,0,567,360))
  if i==9:return frame(2,k).crop((583,0,1150,360))
  return frame(i,k)
 frames=[get(k) for k in range(count)]
 lengths=[ms]*count
 lengths[-1]+=period-count*ms
 # Start with a complete panel even if animation is disabled.
 cut=count-1 if i!=1 else 45
 if i!=1:
  lengths[-1]-=500
  frames.append(frames[-1]);lengths.append(500)
  cut=count
 frames=frames[cut:]+frames[:cut];lengths=lengths[cut:]+lengths[:cut]
 frames[0].save('assets/'+names[i]+'.gif',save_all=True,append_images=frames[1:],duration=lengths,loop=0,optimize=False)
def publish():
 path=Path('README.md')
 before,tail=path.read_text(encoding='utf-8').split('<!-- activity:start -->')
 after=tail.split('<!-- activity:end -->')[1]
 block="""<!-- activity:start -->
<p align="center">
<a href="https://github.com/AmarjeetJyotis?tab=repositories"><img width="49%" src="assets/stats.gif" alt="Commits, PRs and issues in the past year, plus current public non-fork stars and repositories"></a>
<a href="https://github.com/AmarjeetJyotis?tab=repositories"><img width="49%" src="assets/languages.gif" alt="Primary languages by public non-fork repository count"></a>
</p>

<a href="https://github.com/AmarjeetJyotis#year-list-container"><img width="100%" src="assets/contributions.gif" alt="Contributions, current and longest streak in the past year"></a>
<!-- activity:end -->"""
 path.write_text(before+block+after,encoding='utf-8')
if __name__=='__main__':
 prepare(fetch())
 if not days or not values[-1]:raise RuntimeError('No account data returned. Keeping previous graphics.')
 for i in range(10):render(i)
 publish()
