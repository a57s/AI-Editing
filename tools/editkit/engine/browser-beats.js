/* Local Web Audio quick analysis. No uploads, fonts, libraries or CDN. */
"use strict";
function quickBeats(buffer, fps) {
  const hz = 200, sr = buffer.sampleRate, duration = buffer.duration;
  const N = Math.ceil(duration * hz);
  if (N < 50) throw Error("Die Datei ist kürzer als 0,25 Sekunden.");
  const arr = () => new Float64Array(N);
  const bass = arr(), mid = arr(), high = arr(), wave = arr();
  const channels = Array.from({length:buffer.numberOfChannels}, (_,i)=>buffer.getChannelData(i));
  const lp = 1-Math.exp(-2*Math.PI*155/sr), mp = 1-Math.exp(-2*Math.PI*1700/sr);
  let a = 0, b = 0;
  for (let i=0; i<N; ++i) {
    const end = Math.min(buffer.length, Math.floor((i+1)*sr/hz));
    for (let j=Math.floor(i*sr/hz); j<end; ++j) {
      let x=0;
      for (let c=0; c<channels.length; ++c) x+=channels[c][j];
      x/=channels.length;
      a+=lp*(x-a);
      b+=mp*(x-b);
      bass[i]+=a*a;
      mid[i]+=(b-a)**2;
      high[i]+=(x-b)**2;
      wave[i]=Math.max(wave[i],Math.abs(x));
    }
  }
  function average(x,n) {
    const y=arr();
    let sum=0;
    for(let i=0;i<N;i++) {
      sum+=x[i]-(i>=n?x[i-n]:0);
      y[i]=Math.max(0,sum/n);
    }
    return y;
  }
  function norm(x) {
    const s=x.slice().sort(), m=Math.max(1e-8, s[Math.floor(.975*N)], s[N-1]*.1);
    return x.map(v=>Math.min(v/m,1.35));
  }
  const rise=x=>{
    const f=average(x,4).map(Math.sqrt);
    return norm(f.map((v,i)=>Math.max(0,v-(i<5?0:f[i-5]))));
  };
  const low=rise(bass), medium=rise(mid), top=rise(high);
  const e=average(low.map((v,i)=>.54*v+.27*medium[i]+.19*top[i]),4);
  const peak=e.reduce((x,v)=>Math.max(x,v),0);
  const mean=e.reduce((x,v)=>x+v,0)/N;
  const ac=e.map(v=>Math.max(0,v-mean));
  const corr=new Float64Array(745);
  const hits=[];
  for(let i=1;i<N-1;i++) {
    if(e[i]<Math.max(.065,peak*.25) || e[i]<e[i-1] || e[i]<=e[i+1]) continue;
    if(hits.length && i-hits.at(-1)<19) {
      if(e[i]>e[hits.at(-1)]) hits[hits.length-1]=i;
    } else hits.push(i);
  }
  // Estimate the dominant period, then align it to the strongest recurring attacks.
  let best=0, step=0;
  if(hits.length>=3) {
    for(let d=63;d<=740 && d<N;d++) {
      let sum=0;
      for(let j=d;j<N;j++) sum+=ac[j]*ac[j-d];
      corr[d]=sum;
    }
    for(let d=65;d<=185;d++) {
      const score=(corr[d]+.46*corr[2*d]+.24*corr[3*d]+.16*corr[4*d])*(1-.035*Math.abs(Math.log2(d/100)));
      if(score>best) { best=score;step=d; }
    }
  }
  const frames=Math.max(1,Math.round(duration*fps));
  function mark(index,strength) {
    const seconds=Math.max(0,index-4)/hz;
    return {seconds:+seconds.toFixed(5),frame:Math.min(frames-1,Math.round(seconds*fps)),strength:+strength.toFixed(3)};
  }
  const attacks=hits.map((h,i)=>({index:i,...mark(h,e[h]/peak)}));
  let beats=[], ratio=0;
  if(step) {
    const left=corr[step-1],right=corr[step+1];
    const T=step+Math.max(-.5,Math.min(.5,.5*(right-left)/Math.max(1e-12,2*corr[step]-left-right)));
    let start=0,score=-1;
    for(let j=0;j<T;j++) {
      let s=0;
      for(const h of hits) {
        const d=(h-j+1.5*T)%T-.5*T;
        s+=e[h]**2*Math.exp(-.5*(d/4.5)**2);
      }
      if(s>score) {score=s;start=j;}
    }
    if(start>T-4) start=0;
    let cur=0,good=0;
    for(let t=start;t<N+4;t+=T) {
      while(cur<hits.length && hits[cur]<t-.115*T) cur++;
      let winner=-1,w=0;
      for(let j=cur;j<hits.length && hits[j]<=t+.115*T;j++) {
        const h=hits[j], q=e[h]*Math.exp(-.5*((h-t)/(.08*T))**2);
        if(q>w) {winner=h;w=q;}
      }
      const m=winner<0?mark(t,0):mark(winner,e[winner]/peak);
      if(m.seconds>=duration) break;
      beats.push({index:beats.length,...m,matched:winner>=0});
      if(winner>=0) {t+=.48*(winner-t);good++;}
    }
    ratio=good/Math.max(1,beats.length);
    if(ratio<.34 || beats.length<3) beats=[];
    step=T;
  }
  const bassLevel=norm(average(bass,9).map(Math.sqrt));
  const sum=new Float64Array(N+1);
  for(let i=0;i<N;i++) sum[i+1]=sum[i]+bassLevel[i];
  let gain=.068,drop=null;
  for(const h of hits) {
    if(h<290 || N-h<110) continue;
    const end=Math.min(h+250,N);
    const diff=((sum[end]-sum[h])/(end-h)-(sum[h-6]-sum[h-240])/234)*e[h]/peak;
    if(diff>gain && bassLevel.slice(h,h+40).some(v=>v>.6)) {
      gain=diff;
      const m=mark(h,1);
      const near=beats.find(b=>Math.abs(b.seconds-m.seconds)<.09)||m;
      drop={seconds:near.seconds,frame:near.frame,source:"candidate"};
    }
  }
  const data={schema_version:1,source_start:0,duration_sec:+duration.toFixed(6),fps,frames,
    bpm:beats.length?+(60*hz/step).toFixed(3):null,tempo_source:beats.length?"browser_estimate":"unknown",
    match_ratio:+ratio.toFixed(3),beats,attacks,drop:beats.length?drop:null};
  return {data,wave};
}
function drawMap({data,wave}) {
  const canvas=$('wave'), c=canvas.getContext('2d');
  const w=canvas.width, h=canvas.height;
  c.fillStyle='#11151a'; c.fillRect(0,0,w,h);
  c.fillStyle='#425562';
  const scale=wave.reduce((v,t)=>Math.max(v,t),1e-7);
  for(let x=0;x<w;x+=3) {
    const lo=Math.floor(x*wave.length/w),hi=Math.min(wave.length,Math.ceil((x+3)*wave.length/w));
    let val=0;
    for(let i=lo;i<hi;i++) val=Math.max(val,wave[i]);
    const size=Math.max(1,val/scale*(h-14));
    c.fillRect(x,(h-size)/2,2,size);
  }
  for(const m of data.beats) {
    c.fillStyle=m.matched?'#92ecde':'#7b869d';
    c.fillRect(m.seconds/data.duration_sec*w,0,2,h);
  }
  if(data.drop) {c.fillStyle='#ff8055';c.fillRect(data.drop.seconds/data.duration_sec*w-2,0,5,h);}
}
function downloadText(name,content,type) {
  const link=document.createElement('a'), url=URL.createObjectURL(new Blob([content],{type}));
  link.download=name;link.href=url;link.click();setTimeout(()=>URL.revokeObjectURL(url),2000);
}
function downloadCSV(data) {
  const rows=[];
  for(const type of ['beats','attacks','drop']) {
    const all=type==='drop'?(data.drop?[data.drop]:[]):data[type];
    all.forEach((v,i)=>rows.push([type,i,v.seconds,v.frame,v.strength??'',v.matched??'']));
  }
  rows.sort((a,b)=>a[2]-b[2]);
  downloadText('beats.csv','type,index,seconds,frame,strength,matched\r\n'+rows.map(r=>r.join(',')).join('\r\n')+'\r\n','text/csv');
}
let result=null;
$('audiofile').onchange=async()=>{
  const f=$('audiofile').files[0];
  if(!f) return;
  result=null;
  $('audiofile').disabled=true;
  $('analysisPanel').hidden=true;
  $('report').textContent='Analysiere die Tonspur lokal …';
  try {
    const Decoder=window.OfflineAudioContext||window.webkitOfflineAudioContext;
    const ctx=new Decoder(1,24000,24000);
    const buf=await ctx.decodeAudioData(await f.arrayBuffer());
    await new Promise(resolve=>setTimeout(resolve,1));
    result=quickBeats(buf,Number($('fps').value));
    const a=result.data;
    const tempo=a.bpm===null?'Kein stabiler Takt':a.bpm.toFixed(2)+' BPM';
    $('report').textContent=[tempo,a.beats.length+' Beats',a.duration_sec.toFixed(2)+' s',
      a.drop?'Möglicher Drop bei '+a.drop.seconds.toFixed(3)+' s':'Kein eindeutiger Drop'].join('  ·  ');
    $('analysisPanel').hidden=false;
    drawMap(result);
  } catch(e) {
    $('report').textContent='Diese Datei lässt sich hier nicht analysieren. Probiere WAV oder MP3 oder nutze „python kit.py beats“ aus der Anleitung.';
  } finally {$('audiofile').disabled=false;}
};
$('beatjson').onclick=()=>downloadText('beats.json',JSON.stringify(result.data,null,2),'application/json');
$('beatcsv').onclick=()=>downloadCSV(result.data);
