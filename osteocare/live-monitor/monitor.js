const $=id=>document.getElementById(id);
const g={g1:[],g2:[],g3:[]};
let running=false,t0=0,rows=[],last=null,live=false;
const fmt=s=>String(s/60|0).padStart(2,'0')+':'+String(s%60|0).padStart(2,'0');
const num=(v,u='°')=>v==null?'--':Math.round(v)+u;
function draw(id){
  const c=$(id),x=c.getContext('2d'),d=g[id];c.width=c.clientWidth;c.height=170;
  if(!d.length){x.fillStyle='#8FA6BC';x.fillText('Waiting for data',10,85);return}
  const all=d.flat(),lo=Math.min(...all),hi=Math.max(...all),r=hi-lo||1;
  d[0].forEach((_,k)=>{x.beginPath();x.strokeStyle=['#00D9FF','#00C9A7','#FFB84D'][k];
    d.forEach((p,i)=>x.lineTo(i*c.width/149,155-(p[k]-lo)/r*140));x.stroke()});
  x.fillStyle='#8FA6BC';x.fillText(hi.toFixed(1),4,10);x.fillText(lo.toFixed(1),4,168);
}
function push(id,v){g[id].push(v);if(g[id].length>150)g[id].shift();draw(id)}
async function history_(){
  let h=[];try{h=await(await fetch('/api/history')).json()}catch(e){}
  $('hist').innerHTML=h.map(s=>`<tr><td>${s.date}</td><td>${fmt(s.duration)}</td><td>${num(s.rom)}</td><td>${s.count}</td></tr>`).join('')||'<tr><td colspan="4">No sessions yet</td></tr>';
}
function buttons(){$('cal').disabled=!live||running;$('start').disabled=!(live&&last&&last.calibrated)||running;$('stop').disabled=!running;$('csv').disabled=running||!rows.length}
async function post(u){const r=await fetch(u,{method:'POST'});return r.ok}
async function stop(){
  running=false;buttons();
  try{await post('/api/stop')}catch(e){}
  history_();
}
$('cal').onclick=async()=>{$('alert').textContent=await post('/api/calibrate')?'':'Calibration failed. Stand still and try again.'};
$('start').onclick=async()=>{if(await post('/api/start')){running=true;t0=Date.now();rows=[];g.g1=[];buttons()}};
$('stop').onclick=stop;
$('csv').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['seconds,knee_angle_deg\n'+rows.join('\n')],{type:'text/csv'}));a.download='knee_session.csv';a.click()};
async function tick(){
  let d={connected:false};
  try{d=await(await fetch('/api/data')).json()}catch(e){}
  live=d.connected;last=d;
  $('status').textContent=live?'● Live':'Sensor Disconnected';
  $('info').textContent=live?`ESP32 connected, both MPU6050 sending at ${d.hz} Hz. ${d.calibrated?'Calibrated.':'Not calibrated.'}`:'Start the backend and connect the ESP32.';
  $('angle').textContent=live?num(d.angle):'--';
  $('speed').textContent=live?num(d.speed,' °/s'):'--';
  $('state').textContent=live&&d.state||'--';
  $('rom').textContent=num(d.rom);$('count').textContent=d.count??'--';
  $('range').textContent=`Flexion max/min: ${num(d.max)} / ${num(d.min)}`;
  if(live){push('g2',d.accel);push('g3',d.gyro);if(d.angle!=null){push('g1',[d.angle]);$('shank').setAttribute('transform',`rotate(${d.angle} 100 90)`)}}
  if(running){const s=(Date.now()-t0)/1000;$('time').textContent=fmt(s);
    if(!live){stop();$('alert').textContent='Sensor disconnected. Session stopped.'}
    else{rows.push(s.toFixed(1)+','+d.angle);$('alert').textContent=d.angle>+$('limit').value?'Angle limit crossed':''}}
  buttons();setTimeout(tick,200);
}
history_();['g1','g2','g3'].forEach(draw);tick();
