/*
 * web_page.h - the phone/computer web page ("app"), stored in flash.
 * It loads once, then asks the sensor for fresh numbers every 3 seconds
 * (fetch "/api") and redraws itself. Tip: on a phone use
 * "Add to Home Screen" and it behaves like an app icon.
 */
#pragma once
#include <Arduino.h>

static const char INDEX_HTML[] PROGMEM = R"HTML(<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="apple-mobile-web-app-capable" content="yes">
<title>Air Sensor</title>
<style>
body{font-family:system-ui,Arial,sans-serif;background:#111;color:#eee;margin:0;padding:12px;max-width:760px;margin:auto}
h1{font-size:20px;margin:4px 0 10px}
.card{border-radius:14px;padding:16px;margin-bottom:10px;background:#555}
.big{font-size:42px;font-weight:700}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}
.t{background:#222;border-radius:10px;padding:10px;border-left:6px solid #555}
.t b{display:block;font-size:24px}
.small{color:#aaa;font-size:13px}
button,a.btn{background:#2a6;color:#fff;border:0;border-radius:8px;padding:10px 14px;font-size:15px;text-decoration:none;display:inline-block;margin:4px 4px 0 0}
canvas{width:100%;height:180px;background:#1b1b1b;border-radius:10px}
</style></head><body>
<h1>Air Sensor <span class="small" id="fw"></span></h1>
<div class="card" id="main"><div class="small">AIR QUALITY</div><div class="big" id="lvl">...</div><div id="why"></div>
<button id="mute" onclick="fetch('/mute',{method:'POST'}).then(load)">Mute alarm sound 1 hour</button></div>
<div class="grid">
 <div class="t" id="tpm"><span class="small">PM2.5 (ug/m3)</span><b id="pm25">-</b><span class="small" id="pmx"></span></div>
 <div class="t" id="tiaq"><span class="small">VOC index (IAQ)</span><b id="iaq">-</b><span class="small" id="iaqx"></span></div>
 <div class="t" id="tgas"><span class="small">Gas vs clean air</span><b id="gas">-</b><span class="small" id="gasx"></span></div>
 <div class="t"><span class="small">Temperature</span><b id="temp">-</b><span class="small" id="tempf"></span></div>
 <div class="t"><span class="small">Humidity</span><b id="rh">-</b><span class="small" id="dew"></span></div>
 <div class="t" id="tmold"><span class="small">Mold risk indicator</span><b id="mold">-</b><span class="small" id="moldx"></span></div>
</div>
<h1 style="margin-top:16px">Last 24 hours</h1>
<canvas id="ch" width="720" height="180"></canvas>
<div class="small">Blue = humidity % (orange line = 70 %), red = PM2.5</div>
<p><a class="btn" href="/history.csv">Download data (CSV)</a>
<a class="btn" href="/settings">Settings</a><a class="btn" href="/update">Firmware update</a>
<a class="btn" href="/api/selfcheck">Self-check results</a></p>
<p class="small">Educational air-quality monitor, estimates only. It is NOT a certified smoke alarm or carbon-monoxide detector and does not replace them. The mold value is a risk indicator from humidity; it cannot detect mold. If you smell gas or smoke, leave and call for help.</p>
<script>
const C={GOOD:'#0a4',MODERATE:'#cb0',POOR:'#e70',BAD:'#d12',DANGER:'#829',WAIT:'#555',LOW:'#0a4',WATCH:'#cb0',HIGH:'#d12'};
function $(i){return document.getElementById(i)}
function col(id,l){$(id).style.borderLeftColor=C[l]||'#555'}
function load(){fetch('/api').then(r=>r.json()).then(d=>{
 $('fw').textContent='v'+d.fw;
 $('lvl').textContent=d.level;$('main').style.background=C[d.level]||'#555';
 $('why').textContent=d.alarm?('ALARM: '+d.alarmText+(d.muted?' (muted)':'')):'';
 $('mute').style.display=d.alarm&&!d.muted?'inline-block':'none';
 $('pm25').textContent=d.pmOk?d.pm25avg.toFixed(0):'--';$('pmx').textContent=d.pmOk?('AQI '+d.aqi+' / PM10 '+d.pm10):'not ready';col('tpm',d.pmLevel);
 $('iaq').textContent=d.iaqAcc>0?d.iaq.toFixed(0):'--';$('iaqx').textContent=d.iaqAcc>0?('accuracy '+d.iaqAcc+'/3, CO2eq '+d.co2eq.toFixed(0)):'learning the room';col('tiaq',d.iaqLevel);
 $('gas').textContent=d.micsWarm?('x'+d.gasRatio.toFixed(2)):'--';$('gasx').textContent=d.micsWarm?(d.micsMv.toFixed(0)+' mV'):'heating up';col('tgas',d.gasLevel);
 $('temp').textContent=d.tempC.toFixed(1)+' C';$('tempf').textContent=(d.tempC*9/5+32).toFixed(0)+' F';
 $('rh').textContent=d.rh.toFixed(0)+' %';$('dew').textContent='dew point '+d.dew.toFixed(1)+' C';
 $('mold').textContent=d.mold;$('moldx').textContent=d.damp24.toFixed(1)+' damp hours / 24 h';col('tmold',d.mold);
}).catch(()=>{$('lvl').textContent='offline?'})}
function chart(){fetch('/api/history').then(r=>r.json()).then(h=>{
 const c=$('ch'),g=c.getContext('2d'),W=c.width,H=c.height;g.clearRect(0,0,W,H);
 const n=Math.min(h.rh.length,144),s=h.rh.length-n;if(n<2)return;
 g.strokeStyle='#e80';g.beginPath();g.moveTo(0,H-0.7*H);g.lineTo(W,H-0.7*H);g.stroke();
 const pmMax=Math.max(50,...h.pm25.slice(s).filter(v=>v>=0));
 function line(a,mx,cl){g.strokeStyle=cl;g.lineWidth=2;g.beginPath();let first=true;
  for(let i=0;i<n;i++){const v=a[s+i];if(v<0){first=true;continue}const x=i*W/(n-1),y=H-v/mx*H;
   if(first){g.moveTo(x,y);first=false}else g.lineTo(x,y)}g.stroke()}
 line(h.rh,100,'#39f');line(h.pm25,pmMax,'#f44');})}
load();chart();setInterval(load,3000);setInterval(chart,60000);
</script></body></html>)HTML";

static const char SETTINGS_HTML_HEAD[] PROGMEM = R"HTML(<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Settings</title>
<style>body{font-family:system-ui,Arial;background:#111;color:#eee;padding:12px;max-width:600px;margin:auto}
input,select{font-size:16px;padding:8px;width:100%;box-sizing:border-box;margin:4px 0 12px}
button{background:#2a6;color:#fff;border:0;border-radius:8px;padding:10px 16px;font-size:16px}
.small{color:#aaa;font-size:13px}a{color:#6cf}</style></head><body>)HTML";

static const char UPDATE_HTML[] PROGMEM = R"HTML(<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Firmware update</title>
<style>body{font-family:system-ui,Arial;background:#111;color:#eee;padding:12px;max-width:600px;margin:auto}
button{background:#2a6;color:#fff;border:0;border-radius:8px;padding:10px 16px;font-size:16px}</style></head><body>
<h2>Firmware update (over Wi-Fi)</h2>
<p>Choose the file <b>firmware.bin</b> from <code>.pio/build/usb/</code> (or <code>ota</code>) and press Upload.
Keep the sensor plugged in. It restarts by itself when done (about 1 minute).</p>
<form method="POST" action="/update" enctype="multipart/form-data">
<input type="file" name="fw" accept=".bin"><br><br><button>Upload</button></form>
<p><a href="/" style="color:#6cf">Back</a></p></body></html>)HTML";
