import re,shutil,sys
f=sys.argv[1] if len(sys.argv)>1 else 'index.html'
shutil.copy(f,f+'.orig')
s=open(f,encoding='utf-8').read()
def rep(old,new):
    global s
    assert s.count(old)==1,'НЕ НАЙДЕНО (или не 1 раз): '+old[:70]
    s=s.replace(old,new)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i)+(len(b) if b.startswith('upd();crTick') or b.startswith('go.onclick') else 0)
    s=s[:i]+new+s[j:]

# 1. Telegram SDK, CSS, модалка
rep('<title>TonClash</title>','<title>TonClash</title>\n<script src="https://telegram.org/js/telegram-web-app.js"></script>')
rep('button:focus-visible{outline-color:var(--blue)}',r'''button:focus-visible{outline-color:var(--blue)}
.sh{position:fixed;inset:0;z-index:30;display:flex;align-items:center;justify-content:center;background:rgba(5,8,25,.7);-webkit-backdrop-filter:blur(26px);backdrop-filter:blur(26px);padding:16px;box-sizing:border-box;pointer-events:auto}.sh.hide{display:none}
.shc{width:min(360px,100%);display:flex;flex-direction:column;gap:12px;background:var(--gl);border:1px solid var(--gb);box-shadow:var(--gs);border-radius:32px;padding:22px;position:relative}
.sht{text-align:center;font-size:26px;font-weight:800;color:#fff}
.shx{position:absolute;top:12px;right:14px;width:32px;height:32px;border-radius:50%;border:0;background:rgba(255,255,255,.14);color:#fff;font-size:18px;cursor:pointer}
#pkgs{display:flex;flex-direction:column;gap:8px}
.pkg{display:flex;justify-content:space-between;align-items:center;padding:14px 16px;border-radius:18px;border:1px solid var(--gb);background:rgba(255,255,255,.12);color:#fff;font:inherit;cursor:pointer}
.pkg b{font-size:19px;color:var(--gold)}.pkg span{font-size:14px;color:rgba(255,255,255,.8)}
.pkg:active{transform:scale(.97)}.pkg:disabled{opacity:.4}
.sherr{min-height:16px;text-align:center;font-size:13px;color:var(--bad)}''')
rep('<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>','''<div id="sh" class="sh hide"><div class="shc st">
  <button id="shx" class="shx" aria-label="Закрыть">✕</button>
  <div class="sht">Пополнить ⭐</div>
  <div id="pkgs"></div>
  <div id="sherr" class="sherr"></div>
  <p class="note">Оплата через Telegram Stars</p>
</div></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>''')

# 2. Новый Supabase
s,n=re.subn(r"const SB_URL='[^']*',SB_KEY='[^']*',FN_URL=SB_URL\+'/functions/v1/stars-pay';",lambda m:"const SB_URL='https://vaqtwabuvhinwtnjxqqh.supabase.co',SB_KEY='sb_publishable_2giQ8ucFni4XzNU0V9YhmQ_QW1WG7Rt',FN_URL=SB_URL+'/functions/v1/stars-pay';",s)
assert n==1,'не найдена строка SB_URL'

# 3. rpc + токен; отключаем клиентский set_balance
rep("let cs='idle',tab='arena'","""let TOK='',RES=null,busy=0,pollT=0;
async function rpc(f,a){try{const r=await fetch(SB_URL+'/rest/v1/rpc/'+f,{method:'POST',headers:{apikey:SB_KEY,'Content-Type':'application/json'},body:JSON.stringify(a)});if(!r.ok)throw 0;return await r.json()}catch(e){say('Ошибка связи<span class="sub">Попробуйте ещё раз</span>','l');return null}}
let cs='idle',tab='arena'""")
rep("const save=()=>{try{localStorage.setItem('sr_bal_'+U,bal)}catch(e){}syncBal()};","const save=()=>{try{localStorage.setItem('sr_bal_'+U,bal)}catch(e){}};")

# 4. Арена
rep("""$('#play').onclick=()=>{
  if(bal<bet||state!=='idle')return;
  bal-=bet;save();state='enter';const d=D[diff];mult=Math.round(rnd(d.r[0],d.r[1])*mf()*100)/100;""","""$('#play').onclick=async()=>{
  if(bal<bet||state!=='idle')return;
  state='enter';upd();const r=await rpc('arena_play',{p_token:TOK,p_bet:bet,p_diff:diff});if(!r){state='idle';upd();return}
  RES=r;bal=r.balance-r.payout;const d=D[diff];mult=r.mult;""")
rep("const win=Math.random()<Math.min(.95,KF/mult),ch=$('#cards').children;","const win=RES.win,ch=$('#cards').children;")
rep("const pay=win?Math.floor(bet*mult):0;rec('A',bet,pay,mult);if(win){bal+=pay;save();burst(0,3,3,0xffd23d,60,10)}","const pay=RES.payout;rec('A',bet,pay,mult);bal=RES.balance;save();if(win){burst(0,3,3,0xffd23d,60,10)}")
rep("const bonus=Math.max(1,Math.round(b*.02));bal+=bonus;save();","const bonus=0;")
rep("$('#lvb').textContent='+'+bonus+' ⭐'","$('#lvb').textContent=''")

# 5. Краш
rep("function crEnd(){cs='crash';","function crEnd(){clearInterval(pollT);cs='crash';")
new_crash="""async function poll(){if(cs!=='run'||cwon)return clearInterval(pollT);const r=await rpc('crash_act',{p_token:TOK,p_cash:false});if(r&&r.crashed){cpt=r.cp;bal=r.balance}}
$('#cgo').onclick=async()=>{
 if(busy)return;
 if(cs==='run'){if(cwon)return;busy=1;const r=await rpc('crash_act',{p_token:TOK,p_cash:true});busy=0;if(!r)return;
  if(r.cashed){cwon=r.mult;cpt=r.cp;bal=r.balance;rec('K',cb0,r.payout,cwon);$('#cs').textContent='Забрал x'+cwon.toFixed(2)+' · +'+r.payout+' ⭐';upd()}
  else if(r.crashed){cpt=r.cp;bal=r.balance}
  return}
 if(cs!=='idle'||bal<bet)return;busy=1;const r=await rpc('crash_start',{p_token:TOK,p_bet:bet});busy=0;if(!r)return;
 bal=r.balance;cb0=bet;cs='run';ct=0;cm=1;cwon=0;cpt=Infinity;crLast=performance.now();
 $('#cm').className='cmu st';$('#ex').style.display='none';$('#cm').textContent='x1.00';$('#cs').textContent='Полёт! Забери до взрыва';
 upd();crTick();clearInterval(pollT);pollT=setInterval(poll,300)};"""
cut("$('#cgo').onclick=()=>{","upd();crTick()};",new_crash)

# 6. Оплата
rep("JSON.stringify({nickname:U,password_hash:PH,stars:+b.dataset.s})","JSON.stringify({token:TOK,stars:+b.dataset.s})")
rep("const q=await fetch(SB_URL+'/rest/v1/players?nickname_key=eq.'+encodeURIComponent(U.toLowerCase())+'&select=balance',{headers:{'apikey':SB_KEY}});const a=await q.json();if(a.length&&a[0].balance>bal){bal=a[0].balance;","const a=await rpc('my_balance',{p_token:TOK});if(a!=null&&a>bal){bal=a;")

# 7. Вход через Telegram
rep("$('#mout').onclick=()=>$('#out').click();","$('#mout').style.display='none';")
cut("(()=>{const au=$('#au'),ne=$('#an')","go.onclick=sub;[ne,pe].forEach(i=>i.onkeydown=e=>{if(e.key==='Enter')sub()})})();","")
auth="""(async()=>{const tg=window.Telegram&&Telegram.WebApp,box=document.querySelector('#au .ac');
 if(!tg||!tg.initData){box.innerHTML='<div class="at">TonClash</div><p class="note" style="font-size:15px">Откройте игру в Telegram: @TonClashRobot</p>';return}
 tg.ready();tg.expand();
 try{const r=await(await fetch(SB_URL+'/functions/v1/tg-auth',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({initData:tg.initData})})).json();
  if(!r.token)throw 0;TOK=r.token;bal=r.balance;games=r.games;
  try{localStorage.setItem('sr_games_'+r.nickname,games)}catch(e){}
  if(U!==r.nickname){try{localStorage.setItem('sr_user',r.nickname)}catch(e){}location.reload();return}
  applyArena(arenaOf(games));$('#au').classList.add('hide');upd()}
 catch(e){box.innerHTML='<div class="at">Ошибка входа</div><p class="note">Закройте и откройте игру заново</p>'}})();
"""
i=s.index("/* подтянуть баланс с сервера при входе */");j=s.index("upd();say('Готов к бою?")
s=s[:i]+auth+s[j:]

# 8. Прячем Craft (пока без серверной версии)
s,n=re.subn(r'<button data-t="craft">.*?</button>','',s,flags=re.S);assert n==1,'кнопка craft не найдена'
open(f,'w',encoding='utf-8').write(s)
print('Готово. Оригинал сохранён как',f+'.orig')
