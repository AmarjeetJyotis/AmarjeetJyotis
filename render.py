from PIL import Image, ImageDraw, ImageFont, ImageOps
from functools import lru_cache
from math import sin,pi
import os,json,urllib.request,random,io
from collections import Counter
from multiprocessing import Pool
user='AmarjeetJyotis'
data=None
avatar=None
if os.getenv('PROFILE_TOKEN'):
 q="""query($login:String!){user(login:$login){contributionsCollection{totalCommitContributions totalIssueContributions totalPullRequestContributions totalPullRequestReviewContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}} repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false,orderBy:{field:PUSHED_AT,direction:DESC}){nodes{primaryLanguage{name}}}}}"""
 req=urllib.request.Request('https://api.github.com/graphql',json.dumps(dict(query=q,variables=dict(login=user))).encode(),{'Authorization':'Bearer '+os.environ['PROFILE_TOKEN'],'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=30) as r: result=json.load(r)
 if result.get('errors'):raise ValueError(result['errors'])
 u=result['data']['user']
 data=u['contributionsCollection']
 langs=Counter(r['primaryLanguage']['name'] for r in u['repositories']['nodes'] if r['primaryLanguage'])
avatar=Image.open('assets/portrait.png').convert('L')
colors='08140c 0e2115 103620 10522a 197737 21a346 36cd54 63ee79 a5fbb0 f0faf1 92ae9b 547360 0d1117 2580ec d2eeff ff942a'.split()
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
 if phase<1.54 or phase>3.08:txt(398,231,'Software Engineer | Cloud & DevOps Enthusiast',26)
 if phase<1.74 or phase>3.24:txt(398,285,'India  /  Cloud-native microservices',20,10,False)
 if phase<1.94 or phase>3.44:txt(398,326,'@AmarjeetJyotis',18,6)
def stats():
 box(565,0,20,360,12)
 if data:
  vals=[data['total'+k+'Contributions'] for k in ('Commit','PullRequest','Issue','PullRequestReview')]
  labels=['Commits','PRs','Issues','Reviews']
  top=langs.most_common(5)
 else:
  labels=['Cake','Forms','Cube','Employee']
  vals=[6,3,3,2];top=[('Java',2),('Python',2)]
 title(28,28,'Stats' if data else 'Project stack','past year' if data else 'tools per project')
 title(608,28,'Languages','public repos' if data else 'featured projects')
 import math
 for i,v in enumerate(vals):
  x=40+i*133;n=round(10*math.log1p(v)/math.log1p(max(vals+[1])))
  h=n if t<6 else min(n,max(0,t-6-i*2))
  for j in range(h):
   for k in range(4):box(x+k*18,259-j*18,15,15,3+j//3)
  txt(x,248-18*h,v,19);txt(x,292,labels[i],15,10)
 txt(201,329,'log scale' if data else 'stack size',14,11)
 total=sum(langs.values()) if data else 4
 levels=[]
 for i,(l,n) in enumerate(top):
  levels.extend([7-i]*round(100*n/total))
  box(869,98+i*42,16,16,7-i);txt(898,98+i*42,l[:14],17);txt(1072,98+i*42,f'{n/total:.0%}',16)
 for i in range(100):
  x,y=i%10,i//10
  box(610+x*22,84+y*22,19,19,(levels+[2]*100)[i] if t<8 or t>8+x+y//2 else 1)
 txt(610,324,'1 square ~ 1% of repositories' if data else 'Primary language by project',15,10,False)
def graph():
 import math
 box(0,0,1150,315,12)
 cal=data['contributionCalendar'] if data else None
 weeks=cal['weeks'] if cal else range(53)
 size=min(20,1060//len(weeks))
 x0=(1150-len(weeks)*size)//2
 targets=[]
 for i,w in enumerate(weeks):
  for j in range(7):
   if cal and j>=len(w['contributionDays']):continue
   n=w['contributionDays'][j]['contributionCount'] if cal else 0
   x=x0+i*size;y=48+j*size
   box(x,y,size-3,size-3,min(7,2+n.bit_length()) if n else 1)
   if n:targets.append((n,x+8,y+8))
 if not cal:
  for j in range(12):
   targets.append((1,x0+size*(2+4*j)+8,56+size*((3*j+4)%7)))
 txt(40,14,'Contributions  /  past year' if cal else 'Contributions  /  animation preview',16,10)
 if cal:txt(921,14,str(cal['totalContributions'])+' total',16,7)
 for k in range(38):
  box((k*159+73)%1140,201+(k*137+t*2)%110,2,2,4)
 ship=round(575-505*math.cos(2*pi*t/240))
 for n,x,y in sorted(targets,reverse=True)[:18]:
  distance=abs(x-ship)
  if distance<45:
   r=9+int((45-distance)/7)
   d.ellipse((x-r,y-r,x+r,y+r),outline=7,width=2)
   if distance<21:
    yy=y+int((260-y)*distance/21)
    box(x,yy,3,10,8)
    box(x-5,y-5,11,11,7)
 d.polygon([(ship,236),(ship-21,281),(ship,271),(ship+21,281)],fill=13)
 d.polygon([(ship,243),(ship-7,267),(ship+7,267)],fill=14)
 for side in [-1,1]:box(ship+side*11,280,3,5+t%5,15)
def streak():
 import datetime
 box(0,0,1150,260,12)
 if not data:
  txt(86,82,'GitHub activity',32)
  txt(86,147,'Run the profile workflow to load contributions and streaks.',24,10)
  return
 cal=data['contributionCalendar']
 days=[v for w in cal['weeks'] for v in w['contributionDays']]
 run=best=0;end=-1;current=0
 for j,a in enumerate(days):
  run=run+1 if a['contributionCount'] else 0
  if run>best:best,end=run,j
  if j==len(days)-2:current=run
 if days[-1]['contributionCount']:current=run
 def dt(j):return datetime.date.fromisoformat(days[j]['date']).strftime('%d %b %y')
 last=len(days)-1-int(not days[-1]['contributionCount'])
 for x in [383,766]:box(x,38,2,180,11)
 for i,(v,label,span) in enumerate([(cal['totalContributions'],'Total contributions',dt(0)+' - '+dt(-1)),(current,'Current streak',dt(last-current+1)+' - '+dt(last) if current else 'No active streak'),(best,'Longest streak',dt(end-best+1)+' - '+dt(end) if best else 'No recorded activity')]):
  x=192+383*i
  if i==1:d.arc((x-56,16,x+56,128),-76,256,fill=15,width=6)
  for y,line,sz,c in [(54,str(v),38,9),(153,label,23,15 if i==1 else 9),(203,span,18,10)]:
   txt(round(x-font(sz,True).getlength(line)/2),y,line,sz,c)
def projects():
 title(30,30,'Projects','selected work')
 for i in range(27):box(662+i*17,32,13,13,1+(i+t//2)%7)
def card(i):
 v,line,more,stack=[
 ("Cake Delight","Route cake orders through an API","gateway and RabbitMQ services.","Java / Spring Boot / Docker"),
 ("Smart Contact Form","Detect and fill contact forms","across different page layouts.","Python / Selenium / OpenAI API"),
 ("AI Rubik’s Cube Solver","Predict the next move from a","scrambled cube state.","Python / TensorFlow / NumPy"),
 ("Employee Management","Manage employee records through","a Spring Boot microservice.","Java / Spring Boot")][i]
 txt(25,30,'>',24,6);txt(54,30,v,24)
 for j in range(9):box(493+j%3*12,26+j//3*12,10,10,2+(j+t//3+i)%6)
 txt(25,90,line,20);txt(25,118,more,20)
 txt(25,177,stack,17,6)
sizes=[370,260,360,315,80,220,220,220,220]
names=['identity','streak','stats','contributions','projects','cake','forms','cube','employee']
def frame(i,k):
 global d,t
 t=k
 a=canvas(1150 if i<5 else 565,sizes[i]);d=ImageDraw.Draw(a)
 if i<5:[hero,streak,stats,graph,projects][i]()
 else:card(i-5)
 return a
def render(i):
 count,ms={0:(150,40),1:(1,100),3:(240,50)}.get(i,(40,140))
 frames=[frame(i,k) for k in range(count)]
 duration=[ms]*count
 if i==0:duration[-1]=5000
 frames[0].save('assets/'+names[i]+'.gif',save_all=True,append_images=frames[1:],duration=duration,loop=0,optimize=False)
if __name__=='__main__':
 os.makedirs('assets',exist_ok=True)
 with Pool(3) as pool:pool.map(render, [1,2,3] if data else range(9))
