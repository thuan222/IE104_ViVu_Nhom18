"""ViVu - local educational intercity bus booking application. Python 3.10+."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import sys
if hasattr(sys.stdout,"reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
import sqlite3, json, os, secrets, hashlib, hmac, re, csv, io, argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse, parse_qs
ROOT=Path(__file__).resolve().parent.parent
DB=Path(os.environ.get('VIVU_DB',str(ROOT/'data'/'vivu.db')))
DEMO_ACCOUNTS=(
 ('Quản trị ViVu','admin@vivu.vn','Admin@123','admin'),
 ('Khách hàng ViVu','khach@vivu.vn','Khach@123','customer'),
)
DEMO_EMAILS={account[1] for account in DEMO_ACCOUNTS}
SECURITY_HEADERS=(
 ('X-Content-Type-Options','nosniff'),
 ('Referrer-Policy','same-origin'),
 ('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"),
)
VIETNAM_TIME=timezone(timedelta(hours=7))

def vietnam_now():
 return datetime.now(VIETNAM_TIME).replace(tzinfo=None)
CITIES=['TP. Hồ Chí Minh','Đà Lạt','Nha Trang','Vũng Tàu','Cần Thơ','Đà Nẵng','Hà Nội','Huế','Phan Thiết','Quy Nhơn','Buôn Ma Thuột','Pleiku','Kon Tum','Đồng Hới','Vinh','Thanh Hóa','Ninh Bình','Hải Phòng','Hạ Long','Sa Pa','Hà Giang','Lạng Sơn','Châu Đốc','Rạch Giá','Cà Mau','Bạc Liêu']
CITIES=list(dict.fromkeys(CITIES))
SCHEDULE_DAYS=91
# Routes, prices and travel times are illustrative data for this student project.
ROUTES=[
 ('TP. Hồ Chí Minh','Đà Lạt',7,280000),('TP. Hồ Chí Minh','Nha Trang',8,320000),
 ('TP. Hồ Chí Minh','Vũng Tàu',3,160000),('TP. Hồ Chí Minh','Cần Thơ',4,180000),
 ('Đà Nẵng','Huế',3,180000),('Hà Nội','Đà Nẵng',14,550000),
 ('TP. Hồ Chí Minh','Phan Thiết',4,200000),('TP. Hồ Chí Minh','Quy Nhơn',12,420000),
 ('TP. Hồ Chí Minh','Buôn Ma Thuột',8,320000),('TP. Hồ Chí Minh','Pleiku',11,400000),
 ('TP. Hồ Chí Minh','Kon Tum',12,430000),('TP. Hồ Chí Minh','Châu Đốc',6,240000),
 ('TP. Hồ Chí Minh','Rạch Giá',6,250000),('TP. Hồ Chí Minh','Cà Mau',8,300000),
 ('TP. Hồ Chí Minh','Bạc Liêu',7,270000),('Cần Thơ','Cà Mau',4,160000),
 ('Cần Thơ','Rạch Giá',3,140000),('Cần Thơ','Châu Đốc',3,150000),
 ('Đà Lạt','Nha Trang',4,200000),('Đà Lạt','Đà Nẵng',13,480000),
 ('Nha Trang','Quy Nhơn',5,230000),('Nha Trang','Đà Nẵng',10,380000),
 ('Đà Nẵng','Quy Nhơn',6,280000),('Đà Nẵng','Pleiku',7,300000),
 ('Đà Nẵng','Đồng Hới',5,220000),('Huế','Đồng Hới',4,180000),
 ('Hà Nội','Huế',13,480000),('Hà Nội','Vinh',6,250000),
 ('Hà Nội','Thanh Hóa',4,180000),('Hà Nội','Ninh Bình',2,120000),
 ('Hà Nội','Hải Phòng',2,130000),('Hà Nội','Hạ Long',3,180000),
 ('Hà Nội','Sa Pa',6,280000),('Hà Nội','Hà Giang',7,300000),
 ('Hà Nội','Lạng Sơn',3,160000),('Hà Nội','Đồng Hới',9,350000),
 ('Hải Phòng','Hạ Long',2,120000),('Vinh','Đà Nẵng',9,350000),
 ('Buôn Ma Thuột','Nha Trang',4,190000),('Pleiku','Kon Tum',2,100000)]
DAILY_SCHEDULES=[
 ('00:30','Sao Việt Travel','Giường nằm 36 chỗ',20000),
 ('05:00','An Bình Travel','Giường nằm 36 chỗ',0),
 ('06:30','ViVu Express','Limousine 24 phòng',70000),
 ('08:00','ViVu Express','Limousine 24 phòng',90000),
 ('09:30','Miền Xanh','Giường nằm 36 chỗ',10000),
 ('11:00','Hành Trình Việt','Limousine 24 phòng',60000),
 ('12:30','Sao Việt Travel','Giường nằm 36 chỗ',10000),
 ('14:30','An Bình Travel','Giường nằm 36 chỗ',0),
 ('16:00','Miền Xanh','Limousine 24 phòng',80000),
 ('18:30','Hành Trình Việt','Giường nằm 36 chỗ',20000),
 ('20:00','Sao Việt Travel','Limousine 24 phòng',80000),
 ('22:00','ViVu Express','Limousine 24 phòng',70000)]
from contextlib import contextmanager
@contextmanager
def connect():
 c=sqlite3.connect(DB,timeout=20); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON')
 try:
  yield c
  c.commit()
 except BaseException:
  c.rollback()
  raise
 finally:
  c.close()
def password(p,s): return hashlib.pbkdf2_hmac('sha256',p.encode(),s.encode(),180000).hex()
SCHEMA='''
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,name TEXT NOT NULL,email TEXT UNIQUE NOT NULL,phone TEXT DEFAULT '',salt TEXT NOT NULL,password TEXT NOT NULL,role TEXT DEFAULT 'customer');
CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,user_id INTEGER REFERENCES users(id),expires TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS trips(id INTEGER PRIMARY KEY,origin TEXT,destination TEXT,departure TEXT,arrival TEXT,operator TEXT,bus_type TEXT,price INTEGER,capacity INTEGER,active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS bookings(id INTEGER PRIMARY KEY,code TEXT UNIQUE,user_id INTEGER REFERENCES users(id),name TEXT,phone TEXT,email TEXT,total INTEGER,status TEXT,payment TEXT,promo TEXT,created TEXT);
CREATE TABLE IF NOT EXISTS legs(id INTEGER PRIMARY KEY,booking_id INTEGER REFERENCES bookings(id),trip_id INTEGER REFERENCES trips(id),pickup TEXT,dropoff TEXT);
CREATE TABLE IF NOT EXISTS seats(trip_id INTEGER REFERENCES trips(id),seat TEXT,booking_id INTEGER REFERENCES bookings(id),PRIMARY KEY(trip_id,seat));
CREATE TABLE IF NOT EXISTS leg_seats(leg_id INTEGER REFERENCES legs(id),seat TEXT,PRIMARY KEY(leg_id,seat));
CREATE TABLE IF NOT EXISTS booking_requests(user_id INTEGER REFERENCES users(id),request_key TEXT,payload_hash TEXT NOT NULL,booking_id INTEGER REFERENCES bookings(id),PRIMARY KEY(user_id,request_key));
'''
PAYMENT_COLUMNS=(('payment_status',"TEXT DEFAULT 'unpaid'"),('payment_submitted_at','TEXT'),('paid_at','TEXT'),('paid_by','INTEGER REFERENCES users(id)'),('refunded_at','TEXT'))
INDEXES='''
CREATE INDEX IF NOT EXISTS idx_trips_route_departure ON trips(origin,destination,departure);
CREATE INDEX IF NOT EXISTS idx_trips_departure ON trips(departure);
CREATE INDEX IF NOT EXISTS idx_bookings_user ON bookings(user_id);
CREATE INDEX IF NOT EXISTS idx_legs_booking ON legs(booking_id);
CREATE INDEX IF NOT EXISTS idx_seats_booking ON seats(booking_id);
'''

def seed_hosted_admin(c,admin_email,admin_password):
 if not admin_email and not admin_password: return
 if (not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',admin_email) or len(admin_email)>254
     or admin_email in DEMO_EMAILS or not 16<=len(admin_password)<=128):
  raise ValueError('Set a distinct admin email and a password of at least 16 characters.')
 existing_admin=c.execute('SELECT role FROM users WHERE email=?',(admin_email,)).fetchone()
 if existing_admin:
  if existing_admin['role']!='admin':
   raise ValueError('The configured admin email already belongs to a customer.')
  return
 salt=secrets.token_hex(16)
 c.execute('INSERT INTO users(name,email,salt,password,role) VALUES(?,?,?,?,?)',('Quản trị ViVu',admin_email,salt,password(admin_password,salt),'admin'))

def init(*,hosted=False,admin_email='',admin_password=''):
 DB.parent.mkdir(parents=True,exist_ok=True)
 with connect() as c:
  c.executescript(SCHEMA+INDEXES)
  columns={r['name'] for r in c.execute('PRAGMA table_info(bookings)')}
  for col,kind in PAYMENT_COLUMNS:
   if col not in columns: c.execute(f'ALTER TABLE bookings ADD COLUMN {col} {kind}')
  if hosted:
   seed_hosted_admin(c,admin_email,admin_password)
  else:
   for name,email,pw,role in DEMO_ACCOUNTS:
    if not c.execute('SELECT id FROM users WHERE email=?',(email,)).fetchone():
     salt=secrets.token_hex(16); c.execute('INSERT INTO users(name,email,phone,salt,password,role) VALUES(?,?,?,?,?,?)',(name,email,'0901234567',salt,password(pw,salt),role))
   # Migrate only the untouched demo account, never a customer's registered name.
   c.execute("UPDATE users SET name='Khách hàng ViVu' WHERE email='khach@vivu.vn' AND name IN ('Nguyễn Quang Thuận','Khách trải nghiệm')")
  seed_schedule(c,(vietnam_now() if hosted else datetime.now()).date())

TRIP_FIELDS='origin,destination,departure,arrival,operator,bus_type,price,capacity'

def schedule_rows(c,start,previous=None):
 first_day=max(start,previous+timedelta(days=SCHEDULE_DAYS)) if previous else start
 existing={(t['origin'],t['destination'],t['departure']) for t in c.execute('SELECT origin,destination,departure FROM trips WHERE departure>=?',(str(first_day),))}
 pending=[]
 for days in range((first_day-start).days,SCHEDULE_DAYS):
  day=start+timedelta(days=days)
  for origin,dest,hours,base in ROUTES:
   for a,b in [(origin,dest),(dest,origin)]:
    for clock,op,kind,extra in DAILY_SCHEDULES:
     departure=datetime.fromisoformat(str(day)+'T'+clock)
     dep=departure.isoformat(timespec='minutes')
     if (a,b,dep) not in existing:
      pending.append((a,b,dep,(departure+timedelta(hours=hours)).isoformat(timespec='minutes'),op,kind,base+extra,24 if '24' in kind else 36))
 return pending

def seed_schedule(c,start):
 c.executemany(f'INSERT INTO trips({TRIP_FIELDS}) VALUES(?,?,?,?,?,?,?,?)',schedule_rows(c,start))

def begin_write(c):
 if isinstance(c,sqlite3.Connection): c.execute('BEGIN IMMEDIATE')
 else: c.lock_writes()

def insert_id(c,statement,values):
 if isinstance(c,sqlite3.Connection): return c.execute(statement,values).lastrowid
 return c.execute(statement+' RETURNING id',values).fetchone()['id']

def tripdict(c,t):
 d=dict(t); d['occupied']=[x['seat'] for x in c.execute('SELECT seat FROM seats WHERE trip_id=?',(t['id'],))]; d['available']=t['capacity']-len(d['occupied']); return d
def details(c,b):
 d=dict(b); d['legs']=[]
 for l in c.execute('SELECT * FROM legs WHERE booking_id=?',(b['id'],)):
  row=dict(l); row['trip']=dict(c.execute('SELECT * FROM trips WHERE id=?',(l['trip_id'],)).fetchone()); row['seats']=[s['seat'] for s in c.execute('SELECT seat FROM leg_seats WHERE leg_id=?',(l['id'],))]; d['legs'].append(row)
 return d
class APIError(Exception):
 def __init__(self,msg,status=400): self.msg=msg; self.status=status
class BookingAPI:
 def __init__(self,headers,body,*,hosted=False,connect_db=connect):
  self.headers=headers
  self.body=body
  self.hosted=hosted
  self.connect_db=connect_db
  self.now=vietnam_now if hosted else datetime.now
  self._db=None
 def reply(self,data,status=200):
  if status<400 and self._db is not None and self._db.in_transaction: self._db.commit()
  return status,json.dumps(data,ensure_ascii=False).encode()
 def user(self,c,required=True,admin=False):
  token=self.headers.get('Authorization','').removeprefix('Bearer ')
  u=c.execute('SELECT u.id,u.name,u.email,u.phone,u.role FROM users u JOIN sessions s ON s.user_id=u.id WHERE s.token=? AND s.expires>?',(token,self.now().isoformat())).fetchone()
  if u and self.hosted and u['email'] in DEMO_EMAILS: u=None
  if required and not u: raise APIError('Vui lòng đăng nhập để tiếp tục.',401)
  if admin and (not u or u['role']!='admin'): raise APIError('Bạn không có quyền quản trị.',403)
  return dict(u) if u else None
 def dispatch(self,method,request_target):
  try:
   url=urlparse(request_target); path=url.path; q={k:v[0] for k,v in parse_qs(url.query).items()}; data={}
   if method!='GET':
    n=int(self.headers.get('Content-Length','0'))
    if n<0 or n>20000: raise APIError('Dung lượng yêu cầu không hợp lệ.',413)
    data=json.loads(self.body.read(n) or '{}')
    if not isinstance(data,dict): raise APIError('Dữ liệu gửi lên phải là một đối tượng JSON.')
   allowed={'/api/meta':['GET'],'/api/me':['GET'],'/api/login':['POST'],'/api/register':['POST'],'/api/logout':['POST'],'/api/profile':['PATCH'],'/api/password':['POST'],'/api/trips':['GET'],'/api/bookings':['GET','POST'],'/api/lookup':['POST'],'/api/admin/dashboard':['GET'],'/api/admin/trips':['POST']}
   expected=allowed.get(path)
   if expected is None and re.fullmatch(r'/api/trips/\d+',path): expected=['GET']
   if expected is None and re.fullmatch(r'/api/bookings/\d+/cancel',path): expected=['POST']
   if expected is None and re.fullmatch(r'/api/admin/trips/\d+',path): expected=['PATCH']
   if expected is None and re.fullmatch(r'/api/bookings/\d+/payment',path): expected=['POST']
   if expected is None and re.fullmatch(r'/api/admin/bookings/\d+/payment',path): expected=['POST']
   if expected and method not in expected: raise APIError('Phương thức yêu cầu không được hỗ trợ.',405)
   with self.connect_db() as c:
    self._db=c
    if path=='/api/meta': return self.reply({'cities':CITIES,'today':str(self.now().date()),'maxDate':str(self.now().date()+timedelta(days=SCHEDULE_DAYS-1)),'routePairs':len(ROUTES),'tripsPerRoute':len(DAILY_SCHEDULES),'tripsPerDay':len(ROUTES)*2*len(DAILY_SCHEDULES),'scheduleDays':SCHEDULE_DAYS})
    if path=='/api/me': return self.reply({'user':self.user(c,False)})
    if path in ['/api/login','/api/register'] and method=='POST':
     email=str(data.get('email','')).strip().lower(); pw=str(data.get('password',''))
     if len(email)>254 or len(pw)>128: raise APIError('Email hoặc mật khẩu vượt quá độ dài cho phép.')
     if self.hosted and email in DEMO_EMAILS:
      if path=='/api/login': raise APIError('Email hoặc mật khẩu chưa đúng.',401)
      raise APIError('Vui lòng dùng địa chỉ email khác để đăng ký.')
     if path.endswith('register'):
      name=str(data.get('name','')).strip(); phone=str(data.get('phone','')).strip()
      if not 2<=len(name)<=100 or len(email)>254 or not 8<=len(pw)<=128 or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email) or len(pw)<8 or not re.fullmatch(r'0\d{9}',phone): raise APIError('Nhập họ tên, email hợp lệ, số điện thoại 10 số và mật khẩu từ 8 ký tự.')
      salt=secrets.token_hex(16)
      try: c.execute('INSERT INTO users(name,email,phone,salt,password) VALUES(?,?,?,?,?)',(name,email,phone,salt,password(pw,salt)))
      except sqlite3.IntegrityError: raise APIError('Email đã được đăng ký.')
     u=c.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
     if not u or not hmac.compare_digest(u['password'],password(pw,u['salt'])): raise APIError('Email hoặc mật khẩu chưa đúng.',401)
     c.execute('DELETE FROM sessions WHERE expires<=?',(self.now().isoformat(),))
     token=secrets.token_urlsafe(32); c.execute('INSERT INTO sessions VALUES(?,?,?)',(token,u['id'],(self.now()+timedelta(days=2)).isoformat())); return self.reply({'token':token,'user':{k:u[k] for k in ['id','name','email','phone','role']}})
    if path=='/api/logout' and method=='POST':
     c.execute('DELETE FROM sessions WHERE token=?',(self.headers.get('Authorization','').removeprefix('Bearer '),)); return self.reply({'ok':True})
    if path=='/api/password' and method=='POST':
     u=self.user(c); current=data.get('currentPassword'); new=data.get('newPassword')
     if not isinstance(current,str) or not isinstance(new,str) or not 8<=len(new)<=128 or len(current)>128: raise APIError('Mật khẩu mới cần từ 8 đến 128 ký tự.')
     begin_write(c)
     saved=c.execute('SELECT salt,password FROM users WHERE id=?',(u['id'],)).fetchone()
     if not hmac.compare_digest(saved['password'],password(current,saved['salt'])): raise APIError('Mật khẩu hiện tại chưa đúng.')
     if current==new: raise APIError('Mật khẩu mới cần khác mật khẩu hiện tại.')
     salt=secrets.token_hex(16)
     c.execute('UPDATE users SET salt=?,password=? WHERE id=?',(salt,password(new,salt),u['id']))
     token=self.headers.get('Authorization','').removeprefix('Bearer ')
     c.execute('DELETE FROM sessions WHERE user_id=? AND token<>?',(u['id'],token))
     return self.reply({'ok':True})
    if path=='/api/profile' and method=='PATCH':
     u=self.user(c); name=str(data.get('name','')).strip(); phone=str(data.get('phone',''))
     if not 2<=len(name)<=100 or not re.fullmatch(r'0\d{9}',phone): raise APIError('Họ tên hoặc số điện thoại không hợp lệ.')
     c.execute('UPDATE users SET name=?,phone=? WHERE id=?',(name,phone,u['id'])); return self.reply({'ok':True})
    if path=='/api/trips' and method=='GET':
     origin=q.get('origin'); destination=q.get('destination'); day=q.get('date','')
     try: valid_day=datetime.strptime(day,'%Y-%m-%d').date()
     except ValueError: raise APIError('Ngày khởi hành không hợp lệ.')
     if day!=str(valid_day) or origin not in CITIES or destination not in CITIES or origin==destination or valid_day<self.now().date() or valid_day>self.now().date()+timedelta(days=SCHEDULE_DAYS-1): raise APIError('Tuyến hoặc ngày khởi hành không hợp lệ.')
     rows=c.execute('SELECT * FROM trips WHERE active=1 AND origin=? AND destination=? AND departure>=? AND departure<? AND departure>? ORDER BY departure',(q.get('origin'),q.get('destination'),q.get('date','')+'T00:00',q.get('date','')+'T99:99',self.now().isoformat(timespec='minutes'))).fetchall(); return self.reply([tripdict(c,t) for t in rows])
    if re.fullmatch(r'/api/trips/\d+',path) and method=='GET':
     t=c.execute('SELECT * FROM trips WHERE id=?',(path.rsplit('/',1)[1],)).fetchone()
     if not t or not t['active'] or t['departure']<=self.now().isoformat(timespec='minutes'): raise APIError('Chuyến xe không còn khả dụng.',404)
     return self.reply(tripdict(c,t))
    if path=='/api/bookings' and method=='GET':
     u=self.user(c); return self.reply([details(c,b) for b in c.execute('SELECT * FROM bookings WHERE user_id=? ORDER BY id DESC',(u['id'],))])
    if path=='/api/lookup' and method=='POST':
     code=data.get('code'); phone=data.get('phone')
     if not isinstance(code,str) or not isinstance(phone,str) or not re.fullmatch(r'VV[A-F0-9]{8}',code.strip().upper()) or not re.fullmatch(r'0[0-9]{9}',phone): raise APIError('Nhập mã vé và số điện thoại hợp lệ.')
     b=c.execute('SELECT * FROM bookings WHERE code=? AND phone=?',(str(data.get('code','')).upper().strip(),data.get('phone'))).fetchone()
     if not b: raise APIError('Không tìm thấy vé khớp mã vé và số điện thoại.',404)
     result=details(c,b); result.pop('email',None); return self.reply(result)
    if path=='/api/bookings' and method=='POST':
     u=self.user(c); name=str(data.get('name','')).strip(); phone=str(data.get('phone','')); email=str(data.get('email','')).strip()
     if not 2<=len(name)<=100 or len(email)>254 or not re.fullmatch(r'0\d{9}',phone) or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email): raise APIError('Thông tin hành khách chưa hợp lệ.')
     legs=data.get('legs',[]); count=data.get('passengers'); payment=data.get('payment'); promo=str(data.get('promo','')).upper().strip()
     if payment not in ['cash','bank']: raise APIError('Phương thức thanh toán không hợp lệ.')
     if type(count)!=int or not 1<=count<=6 or not isinstance(legs,list) or len(legs) not in [1,2]: raise APIError('Số hành khách hoặc hành trình không hợp lệ.')
     if promo not in ['', 'VIVU10']: raise APIError('Mã ưu đãi không hợp lệ.')
     request_key=str(data.get('requestKey','')).strip()
     if request_key and not re.fullmatch(r'[A-Za-z0-9_-]{16,100}',request_key): raise APIError('Mã yêu cầu đặt vé không hợp lệ.')
     core={k:data.get(k) for k in ['name','phone','email','passengers','payment','promo','legs']}
     payload_hash=hashlib.sha256(json.dumps(core,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
     begin_write(c)
     if request_key:
      prior=c.execute('SELECT * FROM booking_requests WHERE user_id=? AND request_key=?',(u['id'],request_key)).fetchone()
      if prior:
       if prior['payload_hash']!=payload_hash: raise APIError('Thông tin đặt vé đã thay đổi. Vui lòng gửi yêu cầu mới.',409)
       return self.reply(details(c,c.execute('SELECT * FROM bookings WHERE id=?',(prior['booking_id'],)).fetchone()))
     total=0; checked=[]
     for l in legs:
      if not isinstance(l,dict) or type(l.get('tripId'))!=int: raise APIError('Thông tin chặng không hợp lệ.')
      t=c.execute('SELECT * FROM trips WHERE id=? AND active=1',(l.get('tripId'),)).fetchone(); ss=l.get('seats',[])
      if not t or t['departure']<=self.now().isoformat(timespec='minutes'): raise APIError('Chuyến xe không còn khả dụng.')
      if not isinstance(ss,list) or any(not isinstance(seat,str) for seat in ss) or len(ss)!=count or len(set(ss))!=count: raise APIError('Vui lòng chọn đủ ghế cho mỗi chiều.')
      valid={f'{x}{i:02}' for x in ['A','B'] for i in range(1,t['capacity']//2+1)}
      if any(s not in valid for s in ss): raise APIError('Ghế không hợp lệ.')
      if any(c.execute('SELECT 1 FROM seats WHERE trip_id=? AND seat=?',(t['id'],s)).fetchone() for s in ss): raise APIError('Một ghế vừa được đặt. Vui lòng tải lại và chọn ghế khác.',409)
      pickup='Bến xe '+t['origin']; dropoff='Bến xe '+t['destination']
      if l.get('pickup') not in [pickup,'Văn phòng '+t['operator']]: raise APIError('Điểm đón không hợp lệ.')
      total+=t['price']*count; checked.append((t,ss,l['pickup'],dropoff))
     if len(checked)==2:
      a,b=checked[0][0],checked[1][0]
      if a['origin']!=b['destination'] or a['destination']!=b['origin'] or b['departure']<=a['arrival']: raise APIError('Chuyến về phải ngược tuyến và khởi hành sau khi chuyến đi đến nơi.')
     if promo: total-=min(total//10,100000)
     code='VV'+secrets.token_hex(4).upper(); bid=insert_id(c,'INSERT INTO bookings(code,user_id,name,phone,email,total,status,payment,promo,created) VALUES(?,?,?,?,?,?,?,?,?,?)',(code,u['id'],name,phone,email,total,'confirmed',payment,promo,self.now().isoformat(timespec='seconds')))
     for t,ss,pick,drop in checked:
      lid=insert_id(c,'INSERT INTO legs(booking_id,trip_id,pickup,dropoff) VALUES(?,?,?,?)',(bid,t['id'],pick,drop))
      for s in ss: c.execute('INSERT INTO seats VALUES(?,?,?)',(t['id'],s,bid)); c.execute('INSERT INTO leg_seats VALUES(?,?)',(lid,s))
     if request_key: c.execute('INSERT INTO booking_requests VALUES(?,?,?,?)',(u['id'],request_key,payload_hash,bid))
     return self.reply(details(c,c.execute('SELECT * FROM bookings WHERE id=?',(bid,)).fetchone()),201)
    if re.fullmatch(r'/api/bookings/\d+/payment',path) and method=='POST':
     u=self.user(c); bid=int(path.split('/')[3]); begin_write(c); b=c.execute('SELECT * FROM bookings WHERE id=? AND user_id=?',(bid,u['id'])).fetchone()
     if not b: raise APIError('Không tìm thấy vé.',404)
     if b['status']=='cancelled' or b['payment']!='bank': raise APIError('Đơn không hỗ trợ yêu cầu xác nhận chuyển khoản.')
     first=c.execute('SELECT min(t.departure) AS first_departure FROM trips t JOIN legs l ON t.id=l.trip_id WHERE l.booking_id=?',(bid,)).fetchone()['first_departure']
     if first<=self.now().isoformat(timespec='minutes'): raise APIError('Chuyến đã khởi hành. Vui lòng liên hệ nhà xe để đối soát.')
     if b['payment_status']=='unpaid': c.execute("UPDATE bookings SET payment_status='review',payment_submitted_at=? WHERE id=?",(self.now().isoformat(timespec='seconds'),bid))
     return self.reply(details(c,c.execute('SELECT * FROM bookings WHERE id=?',(bid,)).fetchone()))
    if re.fullmatch(r'/api/bookings/\d+/cancel',path) and method=='POST':
     u=self.user(c); bid=int(path.split('/')[3]); begin_write(c); b=c.execute('SELECT * FROM bookings WHERE id=?',(bid,)).fetchone()
     if not b or (b['user_id']!=u['id'] and u['role']!='admin'): raise APIError('Không tìm thấy vé.',404)
     if b['status']=='cancelled': raise APIError('Vé đã được hủy.')
     first=c.execute('SELECT min(t.departure) AS first_departure FROM trips t JOIN legs l ON t.id=l.trip_id WHERE l.booking_id=?',(bid,)).fetchone()['first_departure']
     if datetime.fromisoformat(first)-self.now()<timedelta(hours=2): raise APIError('Chỉ có thể hủy trước giờ khởi hành ít nhất 2 giờ.')
     c.execute("UPDATE bookings SET status='cancelled',payment_status=CASE WHEN payment_status='paid' THEN 'refund_pending' ELSE payment_status END WHERE id=?",(bid,)); c.execute('DELETE FROM seats WHERE booking_id=?',(bid,)); result=details(c,c.execute('SELECT * FROM bookings WHERE id=?',(bid,)).fetchone()); result['ok']=True; return self.reply(result)
    if path.startswith('/api/admin/'):
     self.user(c,admin=True)
     if re.fullmatch(r'/api/admin/bookings/\d+/payment',path) and method=='POST':
      u=self.user(c,admin=True); bid=int(path.split('/')[4]); action=data.get('action'); begin_write(c); b=c.execute('SELECT * FROM bookings WHERE id=?',(bid,)).fetchone()
      if not b: raise APIError('Không tìm thấy vé.',404)
      now=self.now().isoformat(timespec='seconds')
      if action=='confirm':
       if b['status']=='cancelled' or b['payment'] not in ['bank','cash']: raise APIError('Không thể xác nhận thanh toán cho đơn này.')
       if b['payment_status'] not in ['unpaid','review','paid']: raise APIError('Trạng thái thanh toán không hợp lệ.')
       if b['payment_status']!='paid': c.execute("UPDATE bookings SET payment_status='paid',paid_at=?,paid_by=? WHERE id=?",(now,u['id'],bid))
      elif action=='refund':
       if b['status']!='cancelled' or b['payment_status'] not in ['review','refund_pending','refunded']: raise APIError('Đơn chưa đủ điều kiện ghi nhận hoàn tiền.')
       if b['payment_status']!='refunded': c.execute("UPDATE bookings SET payment_status='refunded',refunded_at=? WHERE id=?",(now,bid))
      else: raise APIError('Thao tác thanh toán không hợp lệ.')
      return self.reply(details(c,c.execute('SELECT * FROM bookings WHERE id=?',(bid,)).fetchone()))
     if path=='/api/admin/dashboard':
      try: admin_day=datetime.strptime(q.get('date',str(self.now().date()+timedelta(days=1))),'%Y-%m-%d').date()
      except ValueError: raise APIError('Ngày xem lịch không hợp lệ.')
     if path=='/api/admin/dashboard':
      return self.reply({'bookings':[details(c,b) for b in c.execute('SELECT * FROM bookings ORDER BY id DESC')],'users':[dict(x) for x in c.execute('SELECT id,name,email,phone,role FROM users')],'trips':[tripdict(c,t) for t in c.execute('SELECT * FROM trips WHERE departure>=? AND departure<? ORDER BY departure',(q.get('date',str(self.now().date()+timedelta(days=1)))+'T00:00',q.get('date',str(self.now().date()+timedelta(days=1)))+'T99:99'))]})
     if path=='/api/admin/trips' and method=='POST':
      try:
       a,b=data['origin'],data['destination']; dep=datetime.fromisoformat(data['departure']); arr=datetime.fromisoformat(data['arrival']); price=int(data['price']); cap=int(data['capacity']); op=str(data['operator']).strip(); kind=str(data['bus_type']).strip()
       if a not in CITIES or b not in CITIES or a==b or dep<=self.now() or arr<=dep or not 10000<=price<=2000000 or cap not in [24,36] or not 2<=len(op)<=100 or dep.tzinfo is not None or arr.tzinfo is not None or dep.date()>self.now().date()+timedelta(days=SCHEDULE_DAYS-1) or kind not in ['Limousine 24 phòng','Giường nằm 36 chỗ'] or (kind=='Limousine 24 phòng' and cap!=24) or (kind=='Giường nằm 36 chỗ' and cap!=36): raise ValueError()
      except (ValueError,KeyError,TypeError): raise APIError('Thông tin chuyến xe không hợp lệ.')
      c.execute('INSERT INTO trips(origin,destination,departure,arrival,operator,bus_type,price,capacity) VALUES(?,?,?,?,?,?,?,?)',(a,b,dep.isoformat(timespec='minutes'),arr.isoformat(timespec='minutes'),op,kind,price,cap)); return self.reply({'ok':True},201)
     if re.fullmatch(r'/api/admin/trips/\d+',path) and method=='PATCH':
      begin_write(c)
      tid=int(path.rsplit('/',1)[1]); t=c.execute('SELECT * FROM trips WHERE id=?',(tid,)).fetchone()
      if not t: raise APIError('Không tìm thấy chuyến.',404)
      if c.execute('SELECT 1 FROM seats WHERE trip_id=?',(tid,)).fetchone(): raise APIError('Chuyến đã có khách đặt, không thể sửa hoặc ẩn.')
      try:
       price=int(data.get('price',t['price'])); active=int(data.get('active',t['active']))
       if not 10000<=price<=2000000 or active not in [0,1]: raise ValueError()
      except (ValueError,TypeError): raise APIError('Giá hoặc trạng thái không hợp lệ.')
      c.execute('UPDATE trips SET price=?,active=? WHERE id=?',(price,active,tid)); return self.reply({'ok':True})
    raise APIError('Không tìm thấy chức năng.',404)
  except APIError as e: return self.reply({'error':e.msg},e.status)
  except (ValueError,TypeError,KeyError,AttributeError,json.JSONDecodeError,UnicodeDecodeError): return self.reply({'error':'Dữ liệu gửi lên không hợp lệ.'},400)
  except sqlite3.OperationalError as e:
   if 'locked' in str(e).lower(): return self.reply({'error':'Hệ thống đang xử lý đặt vé. Vui lòng thử lại.'},503)
   print(type(e).__name__,'' if self.hosted else str(e)); return self.reply({'error':'Không thể xử lý yêu cầu. Vui lòng thử lại.'},500)
  except Exception as e:
   print(type(e).__name__,'' if self.hosted else str(e)); return self.reply({'error':'Không thể xử lý yêu cầu. Vui lòng thử lại.'},500)

class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw): super().__init__(*a,directory=str(ROOT/'public'),**kw)
 def log_message(self,fmt,*args): pass
 def list_directory(self,path):
  self.send_error(404, 'Not found')
 def end_headers(self):
  for name,value in SECURITY_HEADERS: self.send_header(name,value)
  if not self.path.startswith('/api/'): self.send_header('Cache-Control','no-cache')
  super().end_headers()
 def do_GET(self):
  if not self.path.startswith('/api/'): return super().do_GET()
  self.api('GET')
 def do_POST(self): self.api('POST')
 def do_PATCH(self): self.api('PATCH')
 def api(self,method):
  status,payload=BookingAPI(self.headers,self.rfile).dispatch(method,self.path)
  self.send_response(status)
  self.send_header('Content-Type','application/json; charset=utf-8')
  self.send_header('Cache-Control','no-store')
  self.send_header('Content-Length',str(len(payload)))
  self.end_headers()
  self.wfile.write(payload)

def main():
 parser=argparse.ArgumentParser(); parser.add_argument('--port',type=int,default=8000); parser.add_argument('--open-browser',action='store_true'); args=parser.parse_args()
 init()
 try:
  server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
 except OSError as e:
  print(f'Khong mo duoc cong {args.port}: {e}. Thu lai voi --port 8001.',flush=True)
  raise SystemExit(1)
 url=f'http://localhost:{args.port}'
 print(f'ViVu đang chạy tại {url}',flush=True)
 if args.open_browser:
  import webbrowser
  try: webbrowser.open(url)
  except Exception: print(f'Hay tu mo trinh duyet va truy cap {url}',flush=True)
 try: server.serve_forever()
 except KeyboardInterrupt: pass
 finally: server.server_close()


if __name__ == '__main__':
 main()
