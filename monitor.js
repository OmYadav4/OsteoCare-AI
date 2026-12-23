import { call, listPatients, isVisitor } from './api.js';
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
let visitor=true;
async function history_(){
  if(visitor)return;
  const r=await call('GET','/live/sessions');
  $('hist').innerHTML=(r.ok?r.data:[]).filter(s=>s.patient_id===$('m-pat').value).map(s=>`<tr><td>${new Date(s.date).toLocaleString()}</td><td>${fmt(s.duration)}${s.demo?' (demo)':''}</td><td>${num(s.rom)}</td><td>${s.count}</td></tr>`).join('')||'<tr><td colspan="4">No sessions for this patient</td></tr>';
}
function buttons(){$('cal').disabled=!live||running;$('start').disabled=!(live&&last.calibrated&&$('m-pat').value)||running||last.running;$('stop').disabled=!running;$('csv').disabled=running||!rows.length;$('m-pat').disabled=running}
async function post(u,body){const r=await call('POST','/live/'+u,body);$('alert').textContent=r.ok?'':r.message;return r.ok}
async function stop(){running=false;await post('stop');history_()}
$('cal').onclick=()=>post('calibrate');
$('start').onclick=async()=>{if(await post('start',{patientId:$('m-pat').value})){running=true;t0=Date.now();rows=[];g.g1=[]}};
$('stop').onclick=stop;
$('m-pat').onchange=()=>{rows=[];history_()};
$('csv').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['seconds,knee_angle_deg\n'+rows.join('\n')],{type:'text/csv'}));a.download='knee_session.csv';a.click()};
async function tick(){
  let d={connected:false};
  const r=await call('GET','/live/data');if(r.ok)d=r.data;
  live=d.connected;last=d;
  $('status').textContent=live?(d.demo?'● DEMO (fake data)':'● Live'):'Sensor Disconnected';
  $('info').textContent=live?`ESP32 connected, both MPU6050 sending at ${d.hz} Hz. ${d.calibrated?'Calibrated.':'Not calibrated.'}`:'Connect the ESP32 by USB and check ESP_PORT.';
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
isVisitor().then(v=>{
  visitor=v;
  if(v){$('visitor-note').classList.remove('hidden');['pt-bar','cal','start','stop','csv'].forEach(i=>$(i).classList.add('hidden'));$('hist').closest('.card').classList.add('hidden');return}
  listPatients().then(r=>{
  $('m-pat').replaceChildren(new Option(r.ok?'Select patient…':'Patient list unavailable',''),...(r.patients||[]).map(p=>new Option(`${p.name} (${p.id})`,p.id)));
  const want=new URLSearchParams(location.search).get('patient');if(r.patients?.some(p=>p.id===want))$('m-pat').value=want;
  history_();
});
});
['g1','g2','g3'].forEach(draw);tick();
