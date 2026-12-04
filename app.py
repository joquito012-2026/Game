import streamlit as st

st.set_page_config(
    page_title="Neon Block Arena",
    page_icon="⚡",
    layout="wide",
)

st.markdown("""
<style>
    .stApp {
        background: radial-gradient(circle at top, #10172d 0%, #070916 70%);
    }
    [data-testid="stHeader"] {
        background: transparent;
    }
    .game-shell {
        border: 1px solid rgba(60, 235, 255, 0.18);
        border-radius: 18px;
        overflow: hidden;
        box-shadow: 0 18px 60px rgba(0, 0, 0, 0.38);
    }
    .hero {
        color: #edf8ff;
        margin-bottom: 0.15rem;
    }
    .muted {
        color: #91a1bd;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="hero">⚡ NEON BLOCK ARENA</h1>', unsafe_allow_html=True)
st.markdown('<p class="muted">Survive the neon swarm. Move, aim, and fire.</p>', unsafe_allow_html=True)

with st.sidebar:
    st.header("Controls")
    st.markdown("""
- **Move:** WASD or arrow keys
- **Aim:** Mouse
- **Shoot:** Left click or Space
- **Restart:** R
""")
    st.divider()
    st.caption("Browser edition — no download required")

with st.container():
    st.markdown('<div class="game-shell">', unsafe_allow_html=True)
    import streamlit.components.v1 as components

    components.html(r"""
<div id="arena-wrap" style="width:100%;height:680px;background:#070a18;display:flex;align-items:center;justify-content:center;">
  <canvas id="arena" width="960" height="680" style="width:100%;height:100%;max-height:680px;object-fit:contain;background:#070a18;outline:none;" tabindex="0"></canvas>
</div>
<script>
const canvas = document.getElementById('arena');
const ctx = canvas.getSession?.('2d') || canvas.getContext('2d');
const W = canvas.width, H = canvas.height;
let keys = {}, mouse = {x: W/2, y:H/2, down:false};
let player, bullets, enemies, particles, stars, score, wave, lastShot, started, gameOver, tick;

function rand(a,b){ return a + Math.random*(b-a); }
function clamp(v,a,b){ return Math.max(a,Math.min(b,v)); }

function reset(){
  player={x:W/2,y:H/2,r:17,hp:100,maxHp:100};
  bullets=[]; enemies=[]; particles=[]; score=0; wave=1; lastShot=0;
  started=true; gameOver=false; tick=0;
  stars=Array.from({length:100},()=>({x:Math.random()*W,y:Math.random()*H,s:1+Math.random()*1.5,v:.2+Math.random()*.7}));
}

canvas.addEventListener('mousemove',e=>{const r=canvas.getBoundingClientRect();mouse.x=(e.clientX-r.left)*W/r.width;mouse.y=(e.clientY-r.top)*H/r.height;});
canvas.addEventListener('mousedown',e=>{mouse.down=true;e.preventDefault();canvas.focus();});
window.addEventListener('mouseup',()=>mouse.down=false);
window.addEventListener('keydown',e=>{keys[e.key.toLowerCase()]=true;if([' ','arrowup','arrowdown','arrowleft','arrowright'].includes(e.key.toLowerCase()))e.preventDefault();if(e.key.toLowerCase()==='r'&&gameOver)reset();});
window.addEventListener('keyup',e=>keys[e.key.toLowerCase()]=false);

function spawn(){
  const edge=Math.floor(Math.random()*4); let x,y;
  if(edge===0){x=Math.random()*W;y=110;} if(edge===1){x=Math.random()*W;y=H-40;} 
  if(edge===2){x=35;y=130+Math.random*(H-180);} if(edge===3){x=W-35;y=130+Math.random*(H-180);}
  enemies.push({x,y,r:14+Math.random()*8,hp:2+Math.floor(wave/4),maxHp:2+Math.floor(wave/4),color:['#ff4191','#ffa84b','#9669ff'][Math.floor(Math.random()*3)],speed:.8+wave*.08,lastShot:Math.random()*900});
}

function burst(x,y,color,n=10){for(let i=0;i<n;i++){let a=Math.random()*Math.PI*2,s=Math.random()*4;particles.push({x,y,vx:Math.cos(a)*s,vy:Math.sin(a)*s,life:20+Math.random()*25,color});}}

function update(){
  if(!started||gameOver)return;
  tick++;
  let dx=(keys['d']||keys['arrowright']?1:0)-(keys['a']||keys['arrowleft']?1:0);
  let dy=(keys['s']||keys['arrowdown']?1:0)-(keys['w']||keys['arrowup']?1:0);
  if(dx&&dy){dx*=.7071;dy*=.7071;} 
  player.x=clamp(player.x+dx*5,24,W-24); player.y=clamp(player.y+dy*5,110,H-24);

  if((mouse.down||keys[' '])&&tick-lastShot>12){
    let a=Math.atan2(mouse.y-player.y,mouse.x-player.x);
    bullets.push({x:player.x+Math.cos(a)*24,y:player.y+Math.sin(a)*24,vx:Math.cos(a)*11,vy:Math.sin(a)*11,enemy:false});
    lastShot=tick;
  }

  if(tick%420===0){wave++;}
  if(enemies.length<3+wave&&tick%Math.max(35,115-wave*5)===0)spawn();

  bullets.forEach(b=>{b.x+=b.vx;b.y+=b.vy;if(!b.enemy&&Math.random()<.25)particles.push({x:b.x,y:b.y,vx:0,vy:0,life:12,color:'#3cecff'});});
  bullets=bullets.filter(b=>b.x>-30&&b.x<W+30&&b.y>-30&&b.y<H+30);

  enemies.forEach(e=>{
    let a=Math.atan2(player.y-e.y,player.x-e.x),d=Math.hypot(player.x-e.x,player.y-e.y);
    if(d>160){e.x+=Math.cos(a)*e.speed;e.y+=Math.sin(a)*e.speed;}
    e.lastShot++;
    if(e.lastShot>Math.max(45,100-wave*4)){bullets.push({x:e.x,y:e.y,vx:Math.cos(a)*4.5,vy:Math.sin(a)*4.5,enemy:true});e.lastShot=0;}
  });

  bullets.forEach(b=>{
    if(!b.enemy)enemies.forEach(e=>{if(e.hp>0&&Math.hypot(b.x-e.x,b.y-e.y)<e.r+6){e.hp--;b.x=-999;burst(b.x,b.y,e.color,5);if(e.hp<=0){score+=100;burst(e.x,e.y,e.color,18);e.dead=true;}}});
    else if(Math.hypot(b.x-player.x,b.y-player.y)<player.r+6){b.x=-999;player.hp-=12;burst(player.x,player.y,'#ff4b65',8);if(player.hp<=0)gameOver=true;}
  });
  bullets=bullets.filter(b=>b.x>-100&&b.x<W+100&&b.y>-100&&b.y<H+100);
  enemies=enemies.filter(e=>!e.dead);
  particles.forEach(p=>{p.x+=p.vx;p.y+=p.vy;p.vx*=.97;p.vy*=.97;p.life--;});
  particles=particles.filter(p=>p.life>0);
}

function circle(x,y,r,color,glow){ctx.save();ctx.shadowBlur=glow||12;ctx.shadowColor=color;ctx.fillStyle=color;ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fill();ctx.restore();}

function draw(){
  ctx.fillStyle='#070a18';ctx.fillRect(0,0,W,H);
  stars.forEach(s=>{s.y+=s.v;if(s.y>H)s.y=0;ctx.fillStyle='rgba(100,210,255,.5)';ctx.fillRect(s.x,s.y,s.s,s.s);});
  ctx.strokeStyle='#18304d';ctx.lineWidth=2;ctx.strokeRect(12,12,W-24,H-24);

  ctx.fillStyle='rgba(14,20,40,.95)';ctx.strokeStyle='#263f60';ctx.beginPath();ctx.roundRect(28,24,W-56,74,14);ctx.fill();ctx.stroke();
  ctx.fillStyle='#8da0bf';ctx.font='16px Arial';ctx.fillText('SCORE',48,48);ctx.fillStyle='#3cecff';ctx.font='bold 34px Arial';ctx.fillText(score,48,78);ctx.fillStyle='#8da0bf';ctx.font='16px Arial';ctx.fillText('WAVE',230,48);ctx.fillStyle='#edf8ff';ctx.font='bold 24px Arial';ctx.fillText(wave,230,78);
  ctx.fillStyle='#8da0bf';ctx.font='16px Arial';ctx.fillText('HEALTH',W-180,48);ctx.fillStyle='#25304a';ctx.fillRect(W-180,57,132,12);ctx.fillStyle=player.hp>35?'#55ffaa':'#ff4b65';ctx.fillRect(W-180,57,132*player.hp/player.maxHp,12);

  enemies.forEach(e=>{circle(e.x,e.y,e.r,e.color,18);ctx.fillStyle='#edf8ff';ctx.fillRect(e.x-e.r/2,e.y-e.r/2,e.r,e.r);ctx.fillStyle='#55ffaa';ctx.fillRect(e.x-e.r,e.y-e.r-10,e.r*2*(e.hp/e.maxHp),4);});
  bullets.forEach(b=>circle(b.x,b.y,6,b.enemy?'#ff4191':'#3cecff',16));
  particles.forEach(p=>{ctx.globalAlpha=Math.max(0,p.life/35);circle(p.x,p.y,2,p.color,8);ctx.globalAlpha=1;});
  circle(player.x,player.y,player.r,'#3cecff',24);ctx.fillStyle='#dafcff';ctx.fillRect(player.x-8,player.y-8,16,16);ctx.strokeStyle='#edf8ff';ctx.strokeRect(player.x-player.r/2,player.y-player.r/2,player.r,player.r);

  if(gameOver){ctx.fillStyle='rgba(7,10,24,.78)';ctx.fillRect(0,0,W,H);ctx.textAlign='center';ctx.fillStyle='#ff4b65';ctx.font='bold 70px Arial';ctx.fillText('GAME OVER',W/2,H/2-30);ctx.fillStyle='#edf8ff';ctx.font='28px Arial';ctx.fillText('Final score: '+score,W/2,H/2+20);ctx.fillStyle='#3cecff';ctx.font='22px Arial';ctx.fillText('Press R to restart',W/2,H/2+60);ctx.textAlign='start';}
}

function loop(){update();draw();requestAnimationFrame(loop);}
reset();canvas.focus();loop();
</script>
""", height=680)
    st.markdown('</div>', unsafe_allow_html=True)
