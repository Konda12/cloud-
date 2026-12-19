import json, os, re, sqlite3, uuid
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from homechef_ai import answer_question, AssistantConfigurationError, integration_status

st.set_page_config(page_title="AI HomeChef India", page_icon="🍲", layout="wide", initial_sidebar_state="expanded")
ROOT=Path(__file__).parent
RECIPES=json.loads((ROOT/"recipes.json").read_text(encoding="utf-8"))
DB=ROOT/"homechef.db"

ALIASES={
 "tomatoes":"tomato","tomato":"tomato","onions":"onion","potatoes":"potato","potato":"potato",
 "green chillies":"green chilli","chillies":"green chilli","chili":"green chilli","chilli":"green chilli",
 "rice":"rice","curd":"yogurt","dahi":"yogurt","yoghurt":"yogurt","paneer":"paneer",
 "mirchi":"green chilli","ullipaya":"onion","tomato pandu":"tomato"," biyyam":"rice",
 "pappu":"toor dal","pesalu":"whole green gram","allam":"ginger","vellulli":"garlic",
 "kobbari":"coconut","ghee":"ghee","perugu":"yogurt","kothimeera":"coriander"
}
LANG={
 "English":{"home":"Discover recipes","search":"Find dishes from your ingredients","region":"Region","meal":"Meal","diet":"Diet","max":"Maximum cooking time","all":"All","favorites":"Saved recipes","planner":"Meal planner","support":"Chef support","admin":"Chef review desk","ingredients":"Your ingredients","search_btn":"Find my recipes","results":"Recommended for your pantry","steps":"Cooking mode","missing":"Still needed","add":"Add to shopping list","save":"Save recipe","serves":"Servings","ask":"Ask a cooking question","send":"Send question"},
 "తెలుగు":{"home":"వంటకాలను కనుగొనండి","search":"మీ దగ్గర ఉన్న పదార్థాలతో వంటకాలు వెతకండి","region":"ప్రాంతం","meal":"భోజనం","diet":"ఆహారం","max":"గరిష్ఠ వంట సమయం","all":"అన్నీ","favorites":"ఇష్టమైన వంటకాలు","planner":"భోజన ప్రణాళిక","support":"చెఫ్ సహాయం","admin":"చెఫ్ సమీక్ష","ingredients":"మీ పదార్థాలు","search_btn":"వంటకాలు కనుగొనండి","results":"మీ పదార్థాలకు సరిపోయే వంటకాలు","steps":"వంట విధానం","missing":"ఇంకా కావలసినవి","add":"షాపింగ్ జాబితాకు జోడించండి","save":"సేవ్ చేయండి","serves":"ఎంతమందికి","ask":"వంట గురించి ప్రశ్న అడగండి","send":"ప్రశ్న పంపండి"}
}
def db():
 c=sqlite3.connect(DB,check_same_thread=False)
 c.execute("""CREATE TABLE IF NOT EXISTS favorites (recipe_id INTEGER PRIMARY KEY)""")
 c.execute("""CREATE TABLE IF NOT EXISTS chef_requests (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, question TEXT, status TEXT DEFAULT 'Pending')""")
 c.execute("""CREATE TABLE IF NOT EXISTS chefs (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, qualification TEXT, credential TEXT, status TEXT DEFAULT 'Pending')""")
 c.commit(); return c
conn=db()
def norm(s):
 s=s.strip().lower()
 s=re.sub(r"[^a-z0-9\s-]","",s)
 return ALIASES.get(s,s)
def parse_items(raw):
 return sorted(set(norm(x) for x in re.split(r"[,;\n]+",raw) if norm(x)))
def score(recipe, pantry):
 need=set(recipe["ingredients"]); matched=need & pantry
 return len(matched)/max(len(need),1), matched, need-matched
def allopts(key): return ["All"]+sorted({r[key] for r in RECIPES})
def badge(txt): st.markdown(f"<span class='tag'>{txt}</span>",unsafe_allow_html=True)
st.markdown("""<style>
.stApp{background:linear-gradient(135deg,#fffaf2 0%,#f5fbf7 55%,#f8f5ff 100%);color:#202b27}
.block-container{padding-top:1.6rem;max-width:1440px}
.hero{padding:28px 32px;border-radius:24px;background:linear-gradient(115deg,#143c32,#276b53);color:white;margin-bottom:18px}
.hero h1{font-size:2.25rem;margin:0}.hero p{font-size:1rem;opacity:.9;margin:.45rem 0 0}
.panel{padding:18px;border:1px solid #e5ebe6;border-radius:18px;background:#ffffffcc}
.tag{display:inline-block;padding:4px 10px;border-radius:20px;background:#e8f4ed;color:#1d6244;font-size:12px;margin:2px}
.recipe-title{font-size:1.2rem;font-weight:750;color:#173d31}
.metric{font-size:1.5rem;font-weight:800;color:#1e664b}
div[data-testid="stButton"] button{border-radius:12px}
</style>""",unsafe_allow_html=True)
lang=st.sidebar.selectbox("🌐 Language",list(LANG),index=0)
T=LANG[lang]
st.sidebar.markdown("## 🍲 AI HomeChef India")
page=st.sidebar.radio("Workspace",["Discover","AI cooking assistant","Recipe studio","Voice & video kitchen","Saved recipes","Meal planner","Chef support","Admin: chef verification"],index=0)
st.sidebar.caption("Build 2036 • Pantry-first Indian cooking companion")
st.markdown('<div class="hero"><h1>🍲 AI HomeChef India</h1><p>Every Indian recipe. One helpful cooking companion. &nbsp; | &nbsp; Discover • Learn • Cook • Get guidance</p></div>',unsafe_allow_html=True)

def recipe_card(r, pantry=None):
 sc,matched,missing=score(r,pantry or set())
 with st.container(border=True):
  st.markdown(f'<div class="recipe-title">{r["name"]}</div>',unsafe_allow_html=True)
  badge(r["region"]); badge(r["meal"]); badge(r["diet"]); badge(f'⏱ {r["minutes"]} min')
  st.write(f"**{round(sc*100)}% pantry match** · {len(matched)} ingredients available · {len(missing)} missing")
  st.progress(sc)
  c1,c2=st.columns(2)
  if c1.button("Open recipe",key=f"open{r['id']}",use_container_width=True):
   st.session_state.selected=r["id"]; st.session_state.page="Recipe studio"; st.rerun()
  if c2.button("♡ Save",key=f"fav{r['id']}",use_container_width=True):
   conn.execute("INSERT OR IGNORE INTO favorites(recipe_id) VALUES(?)",(r["id"],)); conn.commit(); st.toast("Saved to your recipes")

if page=="Discover":
 st.subheader(T["home"]); st.write(T["search"])
 a,b=st.columns([2,1])
 with a:
  raw=st.text_area(T["ingredients"],placeholder="e.g. rice, tomato, onion, paneer, green chilli",height=105)
  st.caption("Tip: Enter as many ingredients as you have, separated by commas. Telugu kitchen-word aliases are supported for common ingredients.")
 with b:
  region=st.selectbox(T["region"],allopts("region"))
  meal=st.selectbox(T["meal"],allopts("meal"))
  diet=st.selectbox(T["diet"],allopts("diet"))
  max_time=st.slider(T["max"],10,120,60,5)
  strict=st.checkbox("Only show recipes using ingredients I have",False)
 if st.button(T["search_btn"],type="primary",use_container_width=True):
  st.session_state.pantry=parse_items(raw); st.session_state.did_search=True
 pantry=set(st.session_state.get("pantry",[]))
 if st.session_state.get("did_search"):
  st.subheader(T["results"])
  if pantry: st.write("Pantry:",", ".join(sorted(pantry)))
  found=[]
  for r in RECIPES:
   sc,matched,missing=score(r,pantry)
   if (region=="All" or r["region"]==region) and (meal=="All" or r["meal"]==meal) and (diet=="All" or r["diet"]==diet) and r["minutes"]<=max_time and (not strict or not missing):
    found.append((sc,r))
  found.sort(key=lambda x:(x[0],-x[1]["minutes"]),reverse=True)
  if not found: st.warning("No exact matches. Try removing a filter or adding more pantry items.")
  else:
   st.caption(f"{len(found)} recipes matched your filters. Scores reflect ingredient overlap, not nutritional or allergy certification.")
   cols=st.columns(3)
   for i,(s,r) in enumerate(found):
    with cols[i%3]: recipe_card(r,pantry)
 else:
  st.info("Start by entering ingredients you already have. You can also search without ingredients by leaving the pantry empty and choosing filters.")
  st.markdown("### Popular across India")
  cols=st.columns(4)
  for i,r in enumerate([RECIPES[x] for x in [0,2,12,6]]):
   with cols[i]: recipe_card(r,set())
elif page=="AI cooking assistant":
 st.subheader("✨ AI HomeChef cooking assistant")
 status=integration_status()
 if not status["openai_configured"]:
  st.warning("Add OPENAI_API_KEY to your server-side .env file to enable AI answers.")
 if not status["hindsight_configured"]:
  st.info("Hindsight Cloud is not configured yet. Add HINDSIGHT_API_KEY to enable persistent memory.")
 remember=st.checkbox("Remember my cooking preferences and conversations with Hindsight Cloud",value=False,key="homechef_memory_consent")
 st.caption("Memory is optional. When enabled, this browser session's cooking questions and AI answers can be stored and recalled. Do not share sensitive personal or medical information.")
 if "homechef_chat" not in st.session_state: st.session_state.homechef_chat=[]
 for item in st.session_state.homechef_chat:
  with st.chat_message(item["role"]): st.markdown(item["content"])
 question=st.chat_input("Ask about recipes, ingredients, cooking steps or troubleshooting…")
 if question:
  st.session_state.homechef_chat.append({"role":"user","content":question})
  with st.chat_message("user"): st.markdown(question)
  with st.chat_message("assistant"):
   try:
    if "homechef_user_id" not in st.session_state: st.session_state.homechef_user_id=uuid.uuid4().hex
    language_code={"English":"en-IN","తెలుగు":"te-IN"}.get(lang,"en-IN")
    result=answer_question(question,language=language_code,user_id=st.session_state.homechef_user_id,remember=remember,recipes=RECIPES)
    st.markdown(result["answer"])
    if remember and result["memory_saved"]: st.caption("<Memory saved to Hindsight Cloud>")
    st.session_state.homechef_chat.append({"role":"assistant","content":result["answer"]})
   except AssistantConfigurationError as exc:
    st.error(str(exc))
   except Exception as exc:
    st.error(f"The cooking assistant could not answer right now: {exc}")
 if st.button("Clear chat on this page"):
  st.session_state.homechef_chat=[]; st.rerun()
 st.caption("AI answers are generated by your configured language model and may need verification. Allergy and medical-diet decisions require qualified review.")
elif page=="Recipe studio":
 rid=st.session_state.get("selected")
 r=next((x for x in RECIPES if x["id"]==rid),RECIPES[0])
 st.subheader("👩‍🍳 Recipe studio")
 opts={f'{x["name"]} · {x["region"]}':x for x in RECIPES}
 chosen=st.selectbox("Choose a dish",list(opts),index=list(opts).index(next(k for k,v in opts.items() if v["id"]==r["id"])))
 r=opts[chosen]
 c1,c2,c3=st.columns(3)
 c1.metric("Preparation + cooking",f'{r["minutes"]} min')
 c2.metric("Base servings",r["serves"])
 c3.metric("Cuisine region",r["region"])
 servings=st.slider("Adjust servings",1,12,r["serves"])
 st.markdown("### Ingredients")
 for item in r["ingredients"]:
  st.write(f"• {item} — {servings/r['serves']:.2g} × base quantity (adjust to taste)")
 st.markdown("### Guided cooking")
 st.caption("Tick each step as you complete it.")
 for i,step in enumerate(r["steps"]):
  st.checkbox(f"Step {i+1}: {step}",key=f"step_{r['id']}_{i}")
 if st.button("Save this recipe"):
  conn.execute("INSERT OR IGNORE INTO favorites(recipe_id) VALUES(?)",(r["id"],)); conn.commit(); st.success("Saved.")
 if st.button("Add missing ingredients to shopping list"):
  pantry=set(st.session_state.get("pantry",[])); _,_,missing=score(r,pantry)
  st.session_state.shopping=sorted(set(st.session_state.get("shopping",[]))|missing); st.success("Added: "+", ".join(sorted(missing)))
 st.markdown("### Ask the cooking assistant")
 q=st.text_input("Question",placeholder="Why is my gravy too thin?")
 remember_issue=st.checkbox("Save this cooking question to Hindsight memory",value=False,key="remember_recipe_issue")
 if st.button("Ask AI HomeChef") and q:
  try:
   if "homechef_user_id" not in st.session_state: st.session_state.homechef_user_id=uuid.uuid4().hex
   result=answer_question(q,language={"English":"en-IN","తెలుగు":"te-IN"}.get(lang,"en-IN"),user_id=st.session_state.homechef_user_id,remember=remember_issue,recipes=RECIPES)
   st.markdown(result["answer"])
  except AssistantConfigurationError as exc: st.error(str(exc))
  except Exception as exc: st.error(f"Assistant unavailable: {exc}")
 st.caption("AI guidance is generated from your configured model and local recipe catalogue; verify food-safety and allergy information.")
elif page=="Voice & video kitchen":
 st.subheader("🎙️ Voice & video cooking assistant")
 st.write("Use audio and video tools while preparing a recipe. Recording and upload controls work in this Streamlit prototype; browser-based live speech and WebRTC source components are included separately.")
 tab1,tab2,tab3=st.tabs(["🎤 Audio input","🔊 Recipe audio","📹 Cooking video"])
 with tab1:
  st.markdown("### Record a cooking question")
  st.caption("Allow microphone access when your browser asks. The recorded clip can be replayed or downloaded. Automatic transcription requires a configured speech-to-text provider and is not claimed as active here.")
  audio=st.audio_input("Record your cooking question")
  if audio:
   st.audio(audio)
   st.download_button("Download recorded audio",audio.getvalue(),file_name="homechef_cooking_question.wav",mime="audio/wav")
   st.success("Audio captured successfully.")
  uploaded_audio=st.file_uploader("Or upload an audio question",type=["wav","mp3","m4a","ogg"],key="audio_upload")
  if uploaded_audio: st.audio(uploaded_audio)
 with tab2:
  st.markdown("### Listen to cooking instructions")
  rid=st.session_state.get("selected",1)
  rec=next((x for x in RECIPES if x["id"]==rid),RECIPES[0])
  st.write(f"**{rec['name']}**")
  script=" ".join([f"Step {i+1}. {step}" for i,step in enumerate(rec["steps"])])
  st.text_area("Audio narration script",script,height=140)
  tts_language=st.selectbox("Narration language",["English (India)","తెలుగు","हिन्दी"],key="recipe_tts_language")
  tts_code={"English (India)":"en-IN","తెలుగు":"te-IN","हिन्दी":"hi-IN"}[tts_language]
  # Browser-native speech synthesis: no external API key required; available voices depend on the device/browser.
  import json as _json
  tts_text=_json.dumps(script,ensure_ascii=False)
  tts_lang=_json.dumps(tts_code)
  components.html(f"""
  <div style='font-family:Arial,sans-serif;padding:10px;border:1px solid #dce8df;border-radius:12px;background:#f8fcf9'>
    <button id='homechef-speak' style='padding:10px 16px;border:0;border-radius:9px;background:#176448;color:white;cursor:pointer'>▶ Play recipe instructions</button>
    <button id='homechef-stop' style='padding:10px 16px;border:1px solid #b8c9be;border-radius:9px;background:white;cursor:pointer;margin-left:8px'>■ Stop</button>
    <span id='homechef-tts-status' style='margin-left:10px;color:#355b49'>Ready</span>
  </div>
  <script>
    const text = {tts_text}; const lang = {tts_lang};
    const status = document.getElementById('homechef-tts-status');
    document.getElementById('homechef-speak').onclick = () => {{
      if (!('speechSynthesis' in window)) {{ status.textContent='Text-to-speech is not supported in this browser.'; return; }}
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text); utterance.lang = lang;
      utterance.onstart = () => status.textContent='Speaking…';
      utterance.onend = () => status.textContent='Finished';
      utterance.onerror = () => status.textContent='Could not play. Check available voices.';
      window.speechSynthesis.speak(utterance);
    }};
    document.getElementById('homechef-stop').onclick = () => {{ window.speechSynthesis.cancel(); status.textContent='Stopped'; }};
  </script>
  """,height=78)
  st.caption("Uses your browser/device speech engine. Telugu and Hindi voice availability varies by device; this is local browser TTS, not a cloud AI voice service.")
 with tab3:
  st.markdown("### Cooking video assistant")
  st.caption("Upload a cooking clip to review it inside the app. Live two-person video consultation source is included in voice_video/ and requires the FastAPI WebSocket signaling service plus HTTPS.")
  vid=st.file_uploader("Upload a cooking video",type=["mp4","mov","webm","m4v"],key="cook_video")
  if vid:
   st.video(vid)
   st.success("Video loaded. This prototype plays the uploaded clip; it does not automatically identify ingredients or judge cooking quality.")
  st.markdown("**Live video source:** `voice_video/frontend/src/components/HomeChefVideoAssistant.tsx`")
  st.markdown("**Signaling service:** `voice_video/backend/video_signaling.py`")
  st.info("For live video calls, run the signaling router in a FastAPI backend and mount the React component in a React frontend. Configure HTTPS, TURN, authentication and expiring room codes before public use.")

elif page=="Saved recipes":
 st.subheader(T["favorites"])
 ids=[x[0] for x in conn.execute("SELECT recipe_id FROM favorites").fetchall()]
 saved=[r for r in RECIPES if r["id"] in ids]
 if not saved: st.info("No saved recipes yet. Save a recipe from Discover or Recipe studio.")
 cols=st.columns(3)
 for i,r in enumerate(saved):
  with cols[i%3]: recipe_card(r,set(st.session_state.get("pantry",[])))
elif page=="Meal planner":
 st.subheader("📅 Weekly meal planner")
 st.write("Build a simple plan from the curated recipe catalogue.")
 days=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
 meals=["Breakfast","Lunch","Dinner"]
 plan=st.session_state.get("plan",{})
 for day in days:
  with st.expander(day):
   cols=st.columns(3)
   for i,m in enumerate(meals):
    choices=[r["name"] for r in RECIPES if r["meal"]==m]
    val=cols[i].selectbox(m,["—"]+choices,key=f"{day}_{m}",index=(["—"]+choices).index(plan.get((day,m),"—")) if plan.get((day,m),"—") in ["—"]+choices else 0)
    plan[(day,m)]=val
 st.session_state.plan=plan
 if st.button("Save weekly plan",type="primary"): st.success("Plan saved for this browser session.")
 if st.button("Generate shopping list"):
  items=set()
  for name in plan.values():
   r=next((x for x in RECIPES if x["name"]==name),None)
   if r: items.update(r["ingredients"])
  st.session_state.shopping=sorted(items); st.success(f"Generated {len(items)} ingredients.")
 if st.session_state.get("shopping"):
  st.markdown("### Shopping list")
  for item in st.session_state.shopping: st.checkbox(item,key="shop_"+item)
elif page=="Chef support":
 st.subheader("👨‍🍳 Verified chef support")
 st.write("Submit a recipe-related question. In this demo, requests enter a review queue; no real chef is connected.")
 name=st.text_input("Your name")
 question=st.text_area(T["ask"],placeholder="How do I get soft idlis?")
 if st.button(T["send"],type="primary"):
  if name.strip() and question.strip():
   conn.execute("INSERT INTO chef_requests(name,question) VALUES(?,?)",(name.strip(),question.strip())); conn.commit(); st.success("Your question was added to the support queue.")
  else: st.warning("Enter your name and cooking question.")
 st.markdown("### Support boundaries")
 st.write("- Cooking methods, ingredient substitutions and recipe troubleshooting only.")
 st.write("- Human replies should come only from approved chef accounts.")
 st.write("- Do not use this channel for medical, allergy-treatment or emergency advice.")
elif page=="Admin: chef verification":
 st.subheader("🛡️ Chef verification desk")
 st.warning("Prototype admin screen: production deployment must add authentication, authorization, secure credential storage and audit logs.")
 with st.expander("Submit chef profile for review",expanded=True):
  n=st.text_input("Chef name"); qual=st.text_input("Qualification / culinary experience"); cred=st.text_input("Credential reference (do not upload sensitive IDs here)")
  if st.button("Submit for verification"):
   if n and qual and cred:
    conn.execute("INSERT INTO chefs(name,qualification,credential) VALUES(?,?,?)",(n,qual,cred)); conn.commit(); st.success("Profile submitted.")
   else: st.error("Complete all fields.")
 rows=conn.execute("SELECT id,name,qualification,credential,status FROM chefs ORDER BY id DESC").fetchall()
 for row in rows:
  with st.container(border=True):
   st.write(f"**{row[1]}** · {row[2]} · Reference: {row[3]} · Status: {row[4]}")
   a,b=st.columns(2)
   if a.button("Approve",key=f"approve{row[0]}"):
    conn.execute("UPDATE chefs SET status='Approved' WHERE id=?",(row[0],)); conn.commit(); st.rerun()
   if b.button("Reject",key=f"reject{row[0]}"):
    conn.execute("UPDATE chefs SET status='Rejected' WHERE id=?",(row[0],)); conn.commit(); st.rerun()
 st.markdown("### Incoming cooking questions")
 for row in conn.execute("SELECT id,name,question,status FROM chef_requests ORDER BY id DESC").fetchall():
  with st.container(border=True):
   st.write(f"**{row[1]}**: {row[2]}"); st.caption(f"Status: {row[3]}")
   if st.button("Mark resolved",key=f"resolve{row[0]}"):
    conn.execute("UPDATE chef_requests SET status='Resolved' WHERE id=?",(row[0],)); conn.commit(); st.rerun()
st.divider()
st.caption("AI HomeChef India • Prototype based on the uploaded Build 2036 submission. Recipe catalogue is a curated starter set, not exhaustive. Allergy and food-safety decisions require verified, context-specific checks.")
