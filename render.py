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
colors='08140c 0e2115 103620 10522a 197737 21a346 36cd54 63ee79 a5fbb0 f0faf1 92ae9b 547360 101810'.split()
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
 rng=random.Random(t)
 for x in range(64):
  for y in range(64):
   val=avatar.getpixel((x,y))
   c=min(8,1+int(val/31+sin(x*.2+y*.1-t*.2)*.52)) if val else 1
   box(28+x*5,25+y*5,4,4,max(1,c) if t==0 or x<8*t else 1)
 txt(398,54,'~/AmarjeetJyotis $ whoami',17,10,False)
 for x in range(name.width):
  for y in range(name.height):
   scramble=7<=t<20 and abs(x-(t-7)*10)<17
   on=rng.random()<.31 if scramble else name.getpixel((x,y))
   box(398+x*7,97+y*7,6,6,(rng.randint(3,7) if scramble else 5+int(1.5+1.4*sin((x-t)*.21))) if on else 1)
 txt(951,191,'Less',13,10)
 for i in range(5):box(996+i*15,191,12,12,2+i)
 txt(1080,191,'More',13,10)
 txt(398,231,'Cloud & DevOps  |  Software Developer',31)
 txt(398,285,'India  /  Cloud-native microservices',20,10,False)
 txt(398,326,'@AmarjeetJyotis',18,6)
def about():
 title(30,30,'About','git log --graph')
 txt(36,90,'$ git log --graph --oneline --decorate',17,10,False)
 rows=[('career','Selected at Accenture as Advanced Associate Software Engineer','offer'),('stream','Cloud-Native Microservices Engineering','focus'),('builds','Java, Spring Boot, Docker and RabbitMQ','projects'),('degree','Computer Science & Engineering, Chandigarh University','2025')]
 for i,(key,v,date) in enumerate(rows):
  y=145+i*48
  if i<3:box(48,y,4,52,4)
  box(41,y,18,18,7 if i==t//4%4 else 4)
  txt(79,y,key,18,5);txt(181,y,v,19);txt(1020,y,date,16,10,False)
def stats():
 box(565,0,20,360,12)
 if data:
  vals=[data['total'+k+'Contributions'] for k in ('Commit','PullRequest','Issue','PullRequestReview')]
  labels=['Commits','PRs','Issues','Reviews']
  top=langs.most_common(5)
 else:
  labels=['Services','AI','Automation','Web']
  vals=[6,5,3,3];top=[('Java',1),('Python',2),('JavaScript',1)]
 title(28,28,'Stats' if data else 'Project stack','past year' if data else 'tools per project')
 title(608,28,'Languages','public repos' if data else 'featured projects')
 import math
 for i,v in enumerate(vals):
  x=40+i*133;n=round(10*math.log1p(v)/math.log1p(max(vals+[1])))
  h=n if t<6 else min(n,max(0,t-6-i*2))
  for j in range(h):
   for k in range(4):box(x+k*18,259-j*18,15,15,3+j//3)
  txt(x,248-18*h,v,19);txt(x,292,labels[i],15,10)
 txt(201,329,'log scale' if data else 'listed tools',14,11)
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
 title(30,28,'Contributions','past year' if data else 'open GitHub activity')
 if data:
  cal=data['contributionCalendar'];weeks=cal['weeks'];days=[a for w in weeks for a in w['contributionDays']]
  values=[a['contributionCount'] for a in days]
  side=[('Contributions',cal['totalContributions']),('Active days',sum(v>0 for v in values)),('Best day',max(values))]
 else:
  weeks=range(53);side=[('Cloud','AWS'),('Containers','Docker'),('Automation','CI/CD')]
 prev=''
 for i,w in enumerate(weeks):
  x=70+16*i
  if data:
   import datetime
   month=datetime.date.fromisoformat(w['contributionDays'][0]['date']).strftime('%b')
   if month!=prev and i<51:txt(x,87,month,13,10)
   prev=month
  for j in range(7):
   if data:
    if j>=len(w['contributionDays']):continue
    n=w['contributionDays'][j]['contributionCount']
    c=1 if not n else min(7,3+n.bit_length())
   else:c=2+int(2+2*sin(i*.34+j*.5-t*.25))
   if 10<t<29 and i>(t-11)*3:c=1
   box(x,115+j*16,14,14,c)
 for j,k in enumerate(['Mon','Wed','Fri']):txt(22,132+j*32,k,13,10)
 for i,(k,v) in enumerate(side):
  txt(954,72+74*i,k,16,10);txt(954,96+74*i,v,29,6 if i==2 else 9)
 txt(69,257,days[0]['date']+'  -  '+days[-1]['date'] if data else 'Decorative preview  /  GitHub Actions loads your activity',17,10)
def projects():
 title(30,30,'Projects','selected work')
 for i in range(27):box(662+i*17,32,13,13,1+(i+t//2)%7)
def card(i):
 v,desc,stack=[('Cake Delight','Cake ordering via an API gateway and','Java / Spring Boot / Docker'),('Pneumonia Detection','Chest X-ray classification with CNNs','Python / TensorFlow / VGG16'),('Smart Contact Automation','Detect and fill web forms across','Python / Selenium / OpenAI API'),('Personal Portfolio','A responsive home for my work,','JavaScript / HTML / CSS')][i]
 txt(25,30,'>',24,6);txt(54,30,v,24)
 for j in range(9):box(493+j%3*12,26+j//3*12,10,10,2+(j+t//3+i)%6)
 txt(25,90,desc,19);txt(25,118,['asynchronous RabbitMQ messages.','and transfer learning.','different website layouts.','experience and contact details.'][i],19)
 txt(25,177,stack,17,6)
sizes=[370,350,360,315,80,220,220,220,220]
names=['identity','about','stats','contributions','projects','cake','cnn','forms','portfolio']
def frame(i,k):
 global d,t
 t=k
 a=canvas(1150 if i<5 else 565,sizes[i]);d=ImageDraw.Draw(a)
 if i<5:[hero,about,stats,graph,projects][i]()
 else:card(i-5)
 if i==1 and 6<=k<=19:
  for j in range(4):
   if k<9+j*3:box(67,136+j*48,1083,39,0)
 return a
def render(i):
 frames=[frame(i,k) for k in range(40)]
 frames[0].save('assets/'+names[i]+'.gif',save_all=True,append_images=frames[1:],duration=140,loop=0,optimize=False)
if __name__=='__main__':
 os.makedirs('assets',exist_ok=True)
 with Pool(4) as pool:pool.map(render,range(9))
