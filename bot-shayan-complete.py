import base64,json,time,random,requests,re,threading,traceback
from datetime import datetime
from Crypto.Cipher import AES
from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15
from Crypto.Hash import SHA256
from Crypto.Util.Padding import pad,unpad
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

shayan_url="https://shadmessenger36.iranlms.ir/"
shayan_av=6
shayan_cl={"app_name":"Main","app_version":"3.1.0","lang_code":"fa","package":"ir.medu.shad","platform":"Android"}
shayan_auth="gkgynizwjrmtpxvmknvjtnwfolxlooxo"
shayan_key_pem="MIICdwIBADANBgkqhkiG9w0BAQEFAASCAmEwggJdAgEAAoGBANMM+VCzCDLodplGvrxJtM3xw32t2H6Swt+odwdYcwBj3zyHC9Ph8rf4LaVVETpiiNnfbAi1pTCLVZ+MnW0qEga4PoNFv+BSgT2rzMTL0JjH+WjC0kVRHm1FAoeeXLv08PjqJ1otLgQs+DNcrwYoKsaBu4/Yn7paAyb1ylBNg3LNAgMBAAECgYAJ7kwnYI7cAZV33hzvGszElnUepQW3fWWcEcvgCM87taqO3Fy36j1G+NYB0Wa17f/TuLA9sxM3aicFeR/JpjdVpO13prbCmaTMTX+vPASGjCi3h4U3q1eqaZcPSEcQJn0c/3V74oWFcs02AFPqxWWnfSe1IoG5gcHc+3mMk8+4hQJBAO8vlVvXkYW16Ds3+KuM/vWQ3AfIM00iVlnQDjkdZ4GFoG3yI9ie22fr7w4Sh8wE2Nn2YkVusSH03evx4QUuK3cCQQDh4xD2xhRsg6WbavJv4NVJVF6wDXmN9cz/fxttpyl8j+5lH4AUdHbcCbnxk1ISEF7i5LdPtmOqK4Lr2YayJtzbAkEA6C6mrCrMRqHYt3OT3uPVs4dVL/C1bBEDBdgjlmnmyiJvI4tEJMnAblbnDiAK1o91+c9kgcX8CNxseNep+Z9h7QJAFbwli7kviel46+V0gnNd0np9ye7h/VjjasouN3TYNxYaWDyZtF4oea+t5qLISNiuaKKdSNxB5sPdCxiZL1cx9QJBAMH/AQV16f/IQXC5VhjTX6+7TjyU6qdnSrmH6vbPy8Piz+DYg18i1DTUlBva2dCGwNpM2gTxuc1aN5lWRyedEZo="

shayan_groups={}
shayan_link_lock=False
shayan_id_lock=False
shayan_monitoring=False
shayan_running=True
shayan_voice_chat_id=None
shayan_trigger="سلام"
shayan_reply="سلام به شما"
shayan_lock_cmd=".قفل گروه"
shayan_unlock_cmd=".باز کردن گروه"
shayan_poll_cmd=".حضور غیاب"
shayan_voters_cmd=".حاضر ها"
shayan_lock_al=[]
shayan_unlock_al=["SendMessages"]
shayan_poll_q="حضور غیاب "
shayan_poll_opts=["حاضرم🙋‍♂️","تایید معلم👨‍⚖️"]
shayan_poll_type="Regular"
shayan_poll_anon=False
shayan_poll_multi=False
shayan_poll_desc=("دانش آموزان عزیز📚 صبحتون با شادی بخیر\nحضور خود را از طریق نظرسنجی بالا اعلام کنید\n( 5 دقیقه تایم برای اعلام حضور هست)⛔️\nپس از این تایم حضور شما ثبت نخواهد شد.")
shayan_bad_words=["کیعر","کیر","کوس","کس","کونی","کون","جاکش","گایید","گاییدی","گاییده","گوه","گه","کثافت","حرومزاده","حرامزاده","هرز","هرزه","لاشی","لش","پدرسگ","مادر سگ","مادرجنده","پدرجنده","جنده","فحش","فحاشی","بی غیرت","بی ناموس","خائن","کیرمرد","کسکش","کیر خر","کون خر","سگ","خوک","الاغ","خر","بی شعور","بی فرهنگ","بی تربیت","بی شرف","کونی","کص","کصخل","کسخل","کص ننه","کس ننه","ننه جنده","بابا جنده","خواهر جنده","خارکسه","گائیدم","گاییدمت","میگامت","میگام","گاییدن","سکس","سکسی","پورن","سوپر","همجنس","لزبین","گای","احمق","ابله","کودن","لاشی"]

def shayan_auth_set(s):
 o=[]
 for c in s:
  if 'a'<=c<='z':o.append(chr(((32-(ord(c)-97))%26)+97))
  elif 'A'<=c<='Z':o.append(chr(((29-(ord(c)-65))%26)+65))
  elif '0'<=c<='9':o.append(chr(((13-(ord(c)-48))%10)+48))
  else:o.append(c)
 return ''.join(o)

def shayan_make_key(s):
 r=s[16:24]+s[0:8]+s[24:32]+s[8:16]
 c=list(r)
 for i,ch in enumerate(c):
  if '0'<=ch<='9':c[i]=chr(((ord(ch)-48+5)%10)+48)
  elif 'a'<=ch<='z':c[i]=chr(((ord(ch)-97+9)%26)+97)
 return ''.join(c)

def shayan_aes_key(a):return shayan_make_key(shayan_auth_set(a)).encode()

def shayan_encrypt(auth,data):
 c=AES.new(shayan_aes_key(auth),AES.MODE_CBC,bytes(16))
 return base64.b64encode(c.encrypt(pad(data.encode(),16))).decode()

def shayan_decrypt(auth,data):
 c=AES.new(shayan_aes_key(auth),AES.MODE_CBC,bytes(16))
 return unpad(c.decrypt(base64.b64decode(data)),16).decode()

def shayan_sign_rsa(data,pem):
 pk=RSA.import_key(base64.b64decode(pem))
 return base64.b64encode(pkcs1_15.new(pk).sign(SHA256.new(data.encode()))).decode()

def shayan_decode(raw,key):
 de=raw.get("data_enc")
 if not de:return raw
 for k in (key,shayan_auth_set(key)):
  try:return json.loads(shayan_decrypt(k,de))
  except:pass
 return {"__error__":"decrypt_failed"}

shayan_session=requests.Session()
retry_strategy=Retry(total=3,backoff_factor=1,status_forcelist=[500,502,503,504])
adapter=HTTPAdapter(max_retries=retry_strategy)
shayan_session.mount("https://",adapter)
shayan_session.headers.update({"User-Agent":"okhttp/4.9.0"})

def shayan_call(method_obj):
 hashed=shayan_auth_set(shayan_auth)
 de=shayan_encrypt(hashed,json.dumps(method_obj,separators=(',',':'),ensure_ascii=False))
 sig=shayan_sign_rsa(de,shayan_key_pem)
 body={"auth":hashed,"api_version":shayan_av,"data_enc":de,"sign":sig}
 try:
  r=shayan_session.post(shayan_url,json=body,timeout=(10,20))
  r.raise_for_status()
  return shayan_decode(r.json(),hashed)
 except Exception as e:
  print(f"[call] {e}")
  return None

def shayan_get_chats():
 return shayan_call({"method":"getChats","input":{"start_id":None},"client":shayan_cl})

def shayan_get_messages(group_guid,limit=20):
 return shayan_call({"method":"getMessages","input":{"object_guid":group_guid,"sort":"FromMax","limit":limit},"client":shayan_cl})

def shayan_send_msg(group_guid,text,reply_to=None):
 inp={"object_guid":group_guid,"rnd":str(random.randint(100000,999999)),"text":text}
 if reply_to:inp["reply_to_message_id"]=str(reply_to)
 return shayan_call({"method":"sendMessage","input":inp,"client":shayan_cl})

def shayan_delete_msg(group_guid,msg_id):
 return shayan_call({"method":"deleteMessages","input":{"object_guid":group_guid,"message_ids":[str(msg_id)],"type":"Global"},"client":shayan_cl})

def shayan_get_group_info(group_guid):
 return shayan_call({"method":"getGroupInfo","input":{"group_guid":group_guid},"client":shayan_cl})

def shayan_get_group_admins(group_guid):
 return shayan_call({"method":"getGroupAdminMembers","input":{"group_guid":group_guid,"start_id":None,"search_text":None},"client":shayan_cl})

def shayan_set_group_access(group_guid,access_list):
 return shayan_call({"method":"setGroupDefaultAccess","input":{"group_guid":group_guid,"access_list":access_list},"client":shayan_cl})

def shayan_create_poll(group_guid):
 return shayan_call({"method":"createPoll","input":{"object_guid":group_guid,"options":shayan_poll_opts,"rnd":str(random.randint(100000,999999)),"question":shayan_poll_q,"type":shayan_poll_type,"is_anonymous":shayan_poll_anon,"allows_multiple_answers":shayan_poll_multi},"client":shayan_cl})

def shayan_get_poll_voters(poll_id,selection_index=0):
 all_voters=[]
 start_id=None
 page=0
 while page<20:
  page+=1
  inp={"poll_id":poll_id,"selection_index":selection_index}
  if start_id:inp["start_id"]=start_id
  r=shayan_call({"method":"getPollOptionVoters","input":inp,"client":shayan_cl})
  if not r or r.get("status")!="OK":break
  data=r.get("data",{}) or {}
  voters=(data.get("voters_abs_objects") or data.get("voters") or data.get("in_chat_members") or data.get("members") or [])
  for v in voters:all_voters.append(v)
  if not data.get("has_continue"):break
  start_id=data.get("next_start_id")
  if not start_id:break
 return all_voters

def shayan_get_user_info(user_guid):
 try:
  r=shayan_call({"method":"getUserInfo","input":{"user_guid":user_guid},"client":shayan_cl})
  if not r or r.get("status")!="OK":return None
  return r.get("data",{}).get("user") or r.get("data",{})
 except:return None

def shayan_format_voter(v,idx=None):
 first=v.get("first_name") or ""
 last=v.get("last_name") or ""
 guid=v.get("object_guid") or v.get("member_guid") or v.get("user_guid") or ""
 username=""
 if guid:
  info=shayan_get_user_info(guid)
  if info:
   username=info.get("username") or ""
   if info.get("first_name"):first=info.get("first_name") or first
   if info.get("last_name"):last=info.get("last_name") or last
  time.sleep(0.3)
 name=f"{first} {last}".strip() or guid
 line=f"@{username} — {name}" if username else f"{name}"
 return f"{idx}. {line}" if idx is not None else line

def shayan_get_user(u):
 u=u.lstrip("@").strip()
 if not u:return None
 return shayan_call({"method":"getObjectByUsername","input":{"username":u},"client":shayan_cl})

def shayan_extract_guid(d):
 if not d:return None
 if "data" in d and isinstance(d["data"],dict):d=d["data"]
 def f(o,dp=0):
  if dp>8:return None
  if isinstance(o,dict):
   for k in ["user_guid","object_guid","member_guid","guid","author_object_guid"]:
    if k in o and o[k] and isinstance(o[k],str) and len(o[k])>10:return o[k]
   for v in o.values():
    x=f(v,dp+1)
    if x:return x
  elif isinstance(o,list):
   for i in o:
    x=f(i,dp+1)
    if x:return x
  return None
 return f(d)

def shayan_ban(g,m):
 return shayan_call({"method":"banGroupMember","input":{"group_guid":str(g),"member_guid":str(m),"action":"Set"},"client":shayan_cl})

def shayan_fmt_user(d):
 if not d:return "❌ هیچ اطلاعاتی دریافت نشد."
 if "data" in d and isinstance(d["data"],dict):d=d["data"]
 l=["shayan","👤 اطلاعات اکانت","━━━━━━━━━━━━━━━━━━━━"]
 u=d.get("user") or d.get("object") or d
 if isinstance(u,dict):
  n=((u.get("first_name") or "")+" "+(u.get("last_name") or "")).strip() or u.get("name") or u.get("title") or "نامشخص"
  l.append(f"📝 نام: {n}")
  if u.get("username"):l.append(f"🆔 یوزرنیم: @{u['username']}")
  g=u.get("user_guid") or u.get("object_guid") or u.get("guid")
  if g:l.append(f"🔑 GUID: {g}")
  if u.get("phone"):l.append(f"📱 شماره: {u['phone']}")
  if "is_verified" in u:l.append(f"✅ تایید شده: {'بله' if u['is_verified'] else 'خیر'}")
  if "is_deleted" in u:l.append(f"🗑 حذف شده: {'بله' if u['is_deleted'] else 'خیر'}")
 l.append("┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈")
 l.append("shayan")
 return "\n".join(l)

def shayan_fmt_admin(a):
 c=a.get("first_name","")
 l=a.get("last_name","")
 fn=f"{c} {l}".strip() if l else c
 if not fn:fn=a.get("name",a.get("title","بدون نام"))
 return {"name":fn,"username":a.get("username",""),"member_guid":a.get("member_guid",""),"join_type":a.get("join_type","Admin"),"promoted_by":a.get("promoted_by_object_guid",""),"is_verified":a.get("is_verified",False)}

def shayan_fmt_group(gd):
 if not gd:return None
 t="shayan\n📊 اطلاعات گروه شما\n━━━━━━━━━━━━━━━━━━━━\n"
 t+=f"📝 نام گروه: {gd.get('group_title','نامشخص')}\n"
 t+=f"🆔 guid: {gd.get('group_guid') or gd.get('object_guid','نامشخص')}\n"
 if gd.get("count_members"):t+=f"👥 عضو ها: {gd['count_members']}\n"
 t+=f"🗑 کاربران حذف شده: {'✅' if gd.get('is_deleted') else '❌'}\n"
 t+=f"✅ درخواست های تایید شده: {'✅' if gd.get('is_verified') else '❌'}\n"
 if gd.get("slow_mode",0)>0:t+=f"🐢 حالت اهسته: {gd['slow_mode']}s\n"
 t+=f"📜 تاریخچه گروه: {gd.get('chat_history_for_new_members','Hidden')}\n"
 t+=f"📢 عضو شده ها: {'✅' if gd.get('event_messages') else '❌'}\n"
 rs=gd.get("chat_reaction_setting",{})
 if rs:t+=f"🎭 رایکشن: {rs.get('reaction_type','N/A')}\n"
 t+=f"🔞 تکرار ها: {'✅' if gd.get('is_restricted_content') else '❌'}\n"
 jri=gd.get("join_request_info",{})
 if jri and jri.get("join_request_count",0)>0:t+=f"📥 درخواست عضو ها: {jri['join_request_count']}\n"
 av=gd.get("avatar_thumbnail",{})
 if av:t+=f"🖼 عکس: {av.get('mime','N/A').upper()}\n"
 t+="┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈\nshayan"
 return t

def shayan_gen_name():
 a=["Fast","Cool","Super","Mega","Ultra","Pro","Elite","Golden","Silver","Diamond","Crystal","Shadow","Storm","Thunder","Blaze","Frost","Cyber","Neo","Turbo","Hyper"]
 b=["Link","Gate","Portal","Path","Way","Room","Hub","Zone","Base","Center","Network","Connect","Bridge","Access","Entry","Pass","Key","Node","Point","Arena"]
 return f"{random.choice(a)}{random.choice(b)}{random.randint(100,999)}"

def shayan_extract_link(r):
 if not r or not isinstance(r,dict):return None
 def f(o,d=0):
  if d>10:return None
  if isinstance(o,dict):
   if "join_link" in o and isinstance(o["join_link"],str):return o["join_link"]
   for v in o.values():
    x=f(v,d+1)
    if x:return x
  elif isinstance(o,list):
   for i in o:
    x=f(i,d+1)
    if x:return x
  return None
 return f(r)

def shayan_create_link(group_guid,title=None):
 if not title:title=shayan_gen_name()
 r=shayan_call({"method":"createJoinLink","input":{"object_guid":group_guid,"title":title,"request_needed":True,"usage_limit":0,"expire_time":None},"client":shayan_cl})
 if r:
  l=shayan_extract_link(r)
  if l:return {"title":title,"join_link":l}
 return None

def shayan_get_links(group_guid):
 links=[]
 r=shayan_get_group_info(group_guid)
 if r and r.get("data"):
  gd=r["data"].get("group") or {}
  cd=r["data"].get("chat") or {}
  if gd.get("join_link"):links.append({"link":gd["join_link"],"title":"لینک اصلی"})
  if cd.get("join_link"):links.append({"link":cd["join_link"],"title":"لینک چت"})
 return links

def shayan_has_link(t):
 for p in [r'https?://',r'shad\.ir',r'www\.',r't\.me',r'\.ir/',r'\.com/',r'\.net/',r'\.org/']:
  if re.search(p,t,re.IGNORECASE):return True
 return False

def shayan_has_bad(t):
 tl=t.lower().replace(" ","")
 return any(w in tl for w in shayan_bad_words)

def shayan_get_dollar():
 try:
  r=requests.get("https://api.wallex.ir/v1/markets",headers={"User-Agent":"Mozilla/5.0"},timeout=3)
  if r.status_code==200:
   u=r.json().get("result",{}).get("symbols",{}).get("USDTTMN",{})
   p=float(u.get("stats",{}).get("lastPrice",0))
   if p>500000:p=p//10
   return f"💵 1.00 USD = {int(p):,} toman\n\n{datetime.now().strftime('%Y/%m/%d | %H:%M:%S')} | shayan"
 except:pass
 return "💵 خطا در دریافت نرخ"

def shayan_get_state(group_guid):
 if group_guid not in shayan_groups:
  shayan_groups[group_guid]={"last_poll_id":None,"last_poll_mid":None,"admins_cache":set(),"admins_time":0,"seen":set(),"first":True}
 return shayan_groups[group_guid]

def shayan_is_admin(group_guid,sender):
 st=shayan_get_state(group_guid)
 now=time.time()
 if now-st["admins_time"]>60:
  r=shayan_get_group_admins(group_guid)
  st["admins_cache"]=set()
  if r and r.get("data"):
   for m in r["data"].get("in_chat_members",[]) or []:
    g=m.get("member_guid") or m.get("object_guid")
    if g:st["admins_cache"].add(str(g))
  st["admins_time"]=now
 return str(sender) in st["admins_cache"]

def shayan_font(text):
 ex={"ایتالیک":{"h":"ℎ"},"دستنویس":{"A":"𝒜","B":"ℬ","E":"ℰ","F":"ℱ","H":"ℋ","I":"ℐ","L":"ℒ","M":"ℳ","R":"ℛ","e":"ℯ","g":"ℊ"},"گوتیک":{"C":"ℭ","H":"ℌ","I":"ℑ","R":"ℜ","Z":"ℨ"},"دوبل":{"C":"ℂ","H":"ℍ","N":"ℕ","P":"ℙ","Q":"ℚ","R":"ℝ","Z":"ℤ"}}
 st=[(".1",0x1D400,0x1D41A,0x1D7CE),(".2",0x1D434,0x1D44E,None),(".3",0x1D468,0x1D482,None),(".4",0x1D49C,0x1D4B6,None),(".5",0x1D4D0,0x1D4EA,None),(".6",0x1D504,0x1D51E,None),(".7",0x1D56C,0x1D586,None),(".8",0x1D538,0x1D552,None),(".9",0x1D5A0,0x1D5BA,0x1D7E2),(".10",0x1D5D4,0x1D5EE,0x1D7EC)]
 out=["فونت های شما با موفقیت ساخته شد😍shayan:"]
 for lb,u,l,d in st:
  sp=ex.get(lb,{})
  cv=[]
  for ch in text:
   if ch in sp:cv.append(sp[ch])
   elif "A"<=ch<="Z":cv.append(chr(u+ord(ch)-ord("A")))
   elif "a"<=ch<="z":cv.append(chr(l+ord(ch)-ord("a")))
   elif d is not None and "0"<=ch<="9":cv.append(chr(d+ord(ch)-ord("0")))
   else:cv.append(ch)
  out.append(f"{lb}: {''.join(cv)}")
 return "\n".join(out)

def shayan_handle_admin(group_guid,msg_id,sender,txt):
 if txt==shayan_lock_cmd:
  r=shayan_set_group_access(group_guid,shayan_lock_al)
  shayan_send_msg(group_guid,"🔒 گروه با موفقیت قفل شد." if r and r.get("status")=="OK" else "❌ خطا در قفل",msg_id)
  return
 if txt==shayan_unlock_cmd:
  r=shayan_set_group_access(group_guid,shayan_unlock_al)
  shayan_send_msg(group_guid,"🔓 گروه با موفقیت باز شد." if r and r.get("status")=="OK" else "❌ خطا در باز کردن",msg_id)
  return
 if txt==shayan_poll_cmd:
  shayan_send_msg(group_guid,"📊 در حال ساخت نظرسنجی...",msg_id)
  r=shayan_create_poll(group_guid)
  if not r or r.get("status")!="OK":
   shayan_send_msg(group_guid,f"❌ نظرسنجی ساخته نشد: {r.get('status_det',r.get('status','?')) if r else 'no response'}",msg_id)
   return
  data=r.get("data",{}) or {}
  mu=data.get("message_update",{}) or {}
  cu=data.get("chat_update",{}) or {}
  poll_mid=mu.get("message_id") or ((cu.get("chat",{}) or {}).get("last_message",{}) or {}).get("message_id")
  poll_id=(data.get("poll_id") or (data.get("poll") or {}).get("poll_id") or (data.get("poll") or {}).get("id") or mu.get("poll_id") or (mu.get("message") or {}).get("poll_id"))
  if poll_mid and not poll_id:
   time.sleep(0.8)
   r2=shayan_get_messages(group_guid,limit=30)
   if r2 and r2.get("status")=="OK":
    for m in r2.get("data",{}).get("messages",[]) or []:
     if str(m.get("message_id"))==str(poll_mid):
      poll_id=(m.get("poll_id") or (m.get("poll") or {}).get("poll_id") or (m.get("poll") or {}).get("id"))
      break
  st=shayan_get_state(group_guid)
  if poll_mid:st["last_poll_mid"]=str(poll_mid)
  if poll_id:st["last_poll_id"]=poll_id
  if poll_mid:
   shayan_send_msg(group_guid,shayan_poll_desc,poll_mid)
  else:
   shayan_send_msg(group_guid,shayan_poll_desc)
  return
 if txt==shayan_voters_cmd:
  st=shayan_get_state(group_guid)
  if not st["last_poll_id"]:
   shayan_send_msg(group_guid,"❌ هنوز نظرسنجی ساخته نشده.",msg_id)
   return
  shayan_send_msg(group_guid,"📋 در حال دریافت لیست حاضرین...",msg_id)
  voters=shayan_get_poll_voters(st["last_poll_id"],selection_index=0)
  if not voters:
   shayan_send_msg(group_guid,"📋 هنوز کسی حضور خود را اعلام نکرده است.",msg_id)
   return
  lines=[f"📋 لیست حاضرین ({len(voters)} نفر):",""]
  for i,v in enumerate(voters,1):lines.append(shayan_format_voter(v,idx=i))
  text="\n".join(lines)
  if len(text)>4000:
   for x in [text[i:i+4000] for i in range(0,len(text),4000)]:
    shayan_send_msg(group_guid,x);time.sleep(0.5)
  else:
   shayan_send_msg(group_guid,text,msg_id)
  return

def shayan_handle(group_guid,msg_id,sender,txt):
 global shayan_link_lock,shayan_id_lock,shayan_monitoring,shayan_voice_chat_id
 if txt in (shayan_lock_cmd,shayan_unlock_cmd,shayan_poll_cmd,shayan_voters_cmd):
  if not shayan_is_admin(group_guid,sender):
   shayan_send_msg(group_guid,"⛔ فقط ادمین‌های همین گروه می‌توانند این دستور را اجرا کنند.",msg_id)
   return
  shayan_handle_admin(group_guid,msg_id,sender,txt)
  return
 if txt==shayan_trigger:
  shayan_send_msg(group_guid,shayan_reply,msg_id)
 elif txt.lower()=="راهنما":
  shayan_send_msg(group_guid,"""____
دستورات بنده اینه لطفا به دستورات با دقت نگاه کنید و آن را درستی تایپ کنید تا ربات به شما به درستی پاسخ دهد‼️
____
قابلیت ها شامل👇:
ساختن کال
حذف لینک ها
حذف ایدی ها
حذف فش ها و پیام های نامناسب 
باز و بست گروه
بازی تاس
ساخت فونت
دریافت اطلاعات گروه
دریافت لیست مدیران گروه
ساخت  لینک 
دریافت لینک ها
دریافت نرخ دلار روز
بن کردن کاربر با یوزرنیم
حضور و غیاب
____
دستورات:
.کال فعال
.بستن کال

.زد فش فعال
.زد فش غیرفعال

.زد لینک فعال
.زد لینک غیرفعال

.زد ایدی فعال
.زد ایدی غیرفعال

.بستن گروه
.بازکردن گروه

.قفل گروه
.باز کردن گروه

.فونت shayan
نکته:اینجا هر اسمی دوست دارید بنویسید فقط قبل اسم فونت بعد فاصله بزارید بعد اسم!

بن @یوزرنیم
.بن @یوزرنیم

.اطلاعات

.دریافت لیست مدیران

.ساخت لینک 

.لینک ها

.تاس

.دلار

.حضور غیاب
.حاضر ها
____
آیدی سازنده:
@shayan_1ir
____
هدف ما بهبود کار در شاد برای کابران شاد است برای حمایت از ما مارا به دوستان خود معرفی کنید با تشکر🕊❤️""",msg_id)
 elif txt.lower()=="ربات":
  shayan_send_msg(group_guid,"سلام دوست عزیز من ربات مدیریت گروه شاد هستم برای استفاده از من. من رو تو گروه خودت عضو کن و مدیر کن تا گروه شما را مدیریت کنم برای دریافت دستورات کلمه راهنما را به بات ارسال کنید با تشکر shayan❤️",msg_id)
 elif txt.lower()=="سلام":
  shayan_send_msg(group_guid,"سلام خوش اومدی عزیزم❤️\nسلاو بخیر هاتی گولم❤️",msg_id)
 elif txt.lower() in ["دلار",".دلار"]:
  shayan_send_msg(group_guid,shayan_get_dollar(),msg_id)
 elif txt.lower()=="تاس":
  n=random.randint(1,6)
  e={1:"⚀",2:"⚁",3:"⚂",4:"⚃",5:"⚄",6:"⚅"}[n]
  shayan_send_msg(group_guid,f"🎲 تاس\n{e} شماره تاس: {n}",msg_id)
 elif txt.lower() in ["اطلاعات","info","groupinfo"]:
  shayan_send_msg(group_guid,"درحال دریافت اطلاعات گروه صبور باشید📿...",msg_id)
  r=shayan_get_group_info(group_guid)
  if r and r.get("data"):
   gd=r["data"].get("group") or {}
   cd=r["data"].get("chat") or {}
   cb={};cb.update(gd);cb.update(cd)
   it=shayan_fmt_group(cb)
   if it:
    if len(it)>4000:
     for x in [it[i:i+4000] for i in range(0,len(it),4000)]:shayan_send_msg(group_guid,x);time.sleep(0.5)
    else:shayan_send_msg(group_guid,it,msg_id)
   else:shayan_send_msg(group_guid,"اطلاعاتی یافت نشد",msg_id)
  else:
   shayan_send_msg(group_guid,"هیچ اطلاعاتی یافت نشد لطفاً من رو در گروه عضو و ادمین کنید",msg_id)
 elif txt.lower() in ["دریافت لیست مدیران","admins","ادمین ها"]:
  shayan_send_msg(group_guid,"درحال دریافت لیست مدیران گروه صبور باشید📿....",msg_id)
  r=shayan_get_group_admins(group_guid)
  if r and r.get("data"):
   ads=r["data"].get("in_chat_members") or []
   fa=[a for a in ads if a.get("join_type","").lower()!="creator"]
   if fa:
    am=f"shayan\n👥 لیست ادمینان گروه\n━━━━━━━━━━━━━━━━━━━━\n📊 : {len(fa)}\n┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈\n\n"
    for i,a in enumerate(fa,1):
     info=shayan_fmt_admin(a)
     am+=f"◈ {i}. {info['name']}\n"
     if info['username']:am+=f"   ├ یوزرنیم: @{info['username']}\n"
     if info['member_guid']:am+=f"   ├ GUID: {info['member_guid']}\n"
     am+=f"   ├ نوع: {info['join_type']}\n"
     if info['is_verified']:am+="   ├ ✅ تایید شده\n"
     am+=f"   └ ادمین شده توسط: {info['promoted_by'] if info['promoted_by'] else '𝐎𝐰𝐧𝐞𝐫'}\n\n"
    am+="┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈\nshayan"
    if len(am)>4000:
     for x in [am[i:i+4000] for i in range(0,len(am),4000)]:shayan_send_msg(group_guid,x);time.sleep(0.5)
    else:shayan_send_msg(group_guid,am,msg_id)
   else:shayan_send_msg(group_guid,"هیچ ادمینی یافت نشد",msg_id)
  else:
   shayan_send_msg(group_guid,"هیچ ادمینی یافت نشد",msg_id)
 elif txt.lower() in ["لینک","ساخت لینک"]:
  shayan_send_msg(group_guid,"درحال ساخت لینک دعوت...",msg_id)
  r=shayan_create_link(group_guid)
  if r:shayan_send_msg(group_guid,f"shayan\n🔗 لینک دعوت جدید\n━━━━━━━━━━━━━━━━━━━━\n📝 {r['title']}\n🔑 {r['join_link']}\n━━━━━━━━━━━━━━━━━━━━\nshayan",msg_id)
  else:shayan_send_msg(group_guid,"لینک جدید ساخته نشد💔",msg_id)
 elif txt.lower() in ["لینک ها","links"]:
  shayan_send_msg(group_guid,"🔍 در حال دریافت لینک های گروه...",msg_id)
  ls=shayan_get_links(group_guid)
  if ls:
   lm="shayan\n🔗 لینک های گروه\n━━━━━━━━━━━━━━━━━━━━\n"
   for i,li in enumerate(ls,1):lm+=f"◈ {i}. {li['title']}\n   └ {li['link']}\n\n"
   lm+="┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈┈\nshayan"
   shayan_send_msg(group_guid,lm,msg_id)
  else:
   r=shayan_create_link(group_guid)
   if r:shayan_send_msg(group_guid,f"shayan\n🔗 لینک جدید\n━━━━━━━━━━━━━━━━━━━━\n📝 {r['title']}\n🔑 {r['join_link']}\n━━━━━━━━━━━━━━━━━━━━\nshayan",msg_id)
   else:shayan_send_msg(group_guid,"هیچ لینکی یافت نشد",msg_id)
 elif txt.lower().startswith("بن ") or txt.lower().startswith(".بن "):
  p=txt.split(maxsplit=1)
  if len(p)<2 or not p[1].strip():
   shayan_send_msg(group_guid,"❌ مثال: بن @shayan_1ir",msg_id)
  else:
   u=p[1].strip()
   shayan_send_msg(group_guid,f"⏳ در حال دریافت و بن @{u.lstrip('@')} ...",msg_id)
   r=shayan_get_user(u)
   if not r:shayan_send_msg(group_guid,"❌ خطا در دریافت اطلاعات",msg_id)
   else:
    mg=shayan_extract_guid(r)
    if not mg:shayan_send_msg(group_guid,"❌ GUID پیدا نشد\n\n"+shayan_fmt_user(r),msg_id)
    else:
     br=shayan_ban(group_guid,mg)
     it=shayan_fmt_user(r)
     if br and (br.get("status")=="OK" or br.get("data")):fm=f"✅ کاربر بن شد!\n\n{it}"
     else:
      ed=br.get("status_det") or br.get("status") or "" if br else ""
      fm=f"❌ خطا در بن\n{ed}\n\n{it}"
     shayan_send_msg(group_guid,fm,msg_id)
 elif txt.lower()=="زد فش فعال":shayan_monitoring=True;shayan_send_msg(group_guid,"✅ زد فش فعال",msg_id)
 elif txt.lower()=="زد فش غیرفعال":shayan_monitoring=False;shayan_send_msg(group_guid,"❌ زد فش غیرفعال",msg_id)
 elif txt.lower()=="زد لینک فعال":shayan_link_lock=True;shayan_send_msg(group_guid,"✅ زد لینک فعال",msg_id)
 elif txt.lower()=="زد لینک غیرفعال":shayan_link_lock=False;shayan_send_msg(group_guid,"❌ زد لینک غیرفعال",msg_id)
 elif txt.lower()=="زد ایدی فعال":shayan_id_lock=True;shayan_send_msg(group_guid,"✅ زد ایدی فعال",msg_id)
 elif txt.lower()=="زد ایدی غیرفعال":shayan_id_lock=False;shayan_send_msg(group_guid,"❌ زد ایدی غیرفعال",msg_id)
 elif txt.lower()=="بستن گروه":
  r=shayan_set_group_access(group_guid,["ViewMembers","ViewAdmins"])
  shayan_send_msg(group_guid,"🔒 بسته شد" if r and r.get("status")=="OK" else "❌ خطا",msg_id)
 elif txt.lower()=="بازکردن گروه":
  r=shayan_set_group_access(group_guid,["ViewMembers","ViewAdmins","SendMessages"])
  shayan_send_msg(group_guid,"🔓 باز شد" if r and r.get("status")=="OK" else "❌ خطا",msg_id)
 elif txt.lower()=="کال فعال":
  r=shayan_call({"method":"createGroupVoiceChat","input":{"chat_guid":group_guid},"client":shayan_cl})
  if r and r.get("status")=="OK":
   data=r.get("data",{})
   shayan_voice_chat_id=data.get("voice_chat_id") or data.get("group_voice_chat_id")
   shayan_send_msg(group_guid,"🎙️ ویس کال ساخته شد",msg_id)
  else:shayan_send_msg(group_guid,"❌ خطا در ساخت ویس کال",msg_id)
 elif txt.lower()=="بستن کال":
  if shayan_voice_chat_id:
   r=shayan_call({"method":"discardGroupVoiceChat","input":{"chat_guid":group_guid,"voice_chat_id":str(shayan_voice_chat_id)},"client":shayan_cl})
   if r and r.get("status")=="OK":
    shayan_voice_chat_id=None
    shayan_send_msg(group_guid,"✅ ویس کال بسته شد",msg_id)
   else:shayan_send_msg(group_guid,"❌ خطا در بستن کال",msg_id)
  else:shayan_send_msg(group_guid,"❌ ویس کال فعالی وجود ندارد",msg_id)
 elif txt.startswith("فونت "):
  o=txt[5:].strip()
  if not o:shayan_send_msg(group_guid,"❌ مثال: فونت Hello",msg_id)
  elif len(o)>300:shayan_send_msg(group_guid,"❌ حداکثر ۳۰۰ نویسه",msg_id)
  else:
   out=shayan_font(o)
   if len(out)>4000:
    for x in [out[i:i+4000] for i in range(0,len(out),4000)]:shayan_send_msg(group_guid,x);time.sleep(0.5)
   else:shayan_send_msg(group_guid,out,msg_id)

def shayan_filter(group_guid,msg_id,txt):
 if shayan_link_lock and shayan_has_link(txt):
  shayan_delete_msg(group_guid,msg_id);return True
 if shayan_id_lock and '@' in txt:
  shayan_delete_msg(group_guid,msg_id);return True
 if shayan_monitoring and shayan_has_bad(txt):
  shayan_delete_msg(group_guid,msg_id);return True
 return False

def shayan_loop():
 print("Shayan bot starting...")
 r=shayan_get_chats()
 if r and r.get("data"):
  for c in r["data"].get("chats",[]) or []:
   g=str(c.get("object_guid",""))
   if g.startswith("g0"):
    shayan_get_state(g)
    print(f"[+] group: {g} | {c.get('title','?')}")
 print(f"watching {len(shayan_groups)} group(s)")
 print("=" * 60)
 while shayan_running:
  try:
   for group_guid in list(shayan_groups.keys()):
    st=shayan_get_state(group_guid)
    r=shayan_get_messages(group_guid,limit=20)
    if not r or r.get("status")!="OK":continue
    msgs=r.get("data",{}).get("messages",[]) or []
    if st["first"]:
     for m in msgs:st["seen"].add(m.get("message_id"))
     st["first"]=False
     continue
    for m in reversed(msgs):
     mid=str(m.get("message_id"))
     if mid in st["seen"]:continue
     st["seen"].add(mid)
     txt=(m.get("text") or "").strip()
     if not txt:continue
     sender=str(m.get("sender_id") or m.get("author_object_guid") or "")
     print(f"[{group_guid[:8]}] {sender[:8]} | {txt[:60]}")
     if shayan_filter(group_guid,mid,txt):continue
     try:shayan_handle(group_guid,mid,sender,txt)
     except Exception as e:print(f"[handle] {e}");traceback.print_exc()
    if len(st["seen"])>5000:st["seen"]=set(list(st["seen"])[-2000:])
   time.sleep(3)
  except KeyboardInterrupt:break
  except Exception as e:
   print(f"[loop] {e}");traceback.print_exc();time.sleep(5)

if __name__=="__main__":
 shayan_loop()