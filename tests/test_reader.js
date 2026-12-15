const fs=require('fs');
global.atob=s=>Buffer.from(s,'base64').toString('binary');
global.WEIGHTS=JSON.parse(fs.readFileSync(__dirname+'/../src/weights.json'));
eval(fs.readFileSync(__dirname+'/../src/reco.js','utf8')+';global.NET=NET');
// optional: train/test.json (written by train/train.py) holds 500 MNIST test digits
if(fs.existsSync(__dirname+'/../train/test.json')){
  const T=JSON.parse(fs.readFileSync(__dirname+'/../train/test.json'));
  let ok=0;T.x.forEach((x,i)=>{const p=NET.forward(Float32Array.from(x,v=>v/255));if(p.indexOf(Math.max(...p))===T.y[i])ok++;});
  console.log('mnist forward',ok/T.x.length);
}
const arc=(cx,cy,rx,ry,a0,a1,n=24)=>Array.from({length:n+1},(_,i)=>{const a=(a0+(a1-a0)*i/n)*Math.PI/180;return[cx+rx*Math.cos(a),cy+ry*Math.sin(a)]});
const D={
0:[arc(.5,.5,.28,.4,-90,270)],
1:[[[.5,.1],[.5,.9]]],
2:[arc(.5,.3,.25,.2,-170,40).concat([[.25,.9],[.8,.9]])],
3:[arc(.45,.3,.25,.2,-150,90).concat(arc(.45,.7,.28,.2,-90,150))],
4:[[[.6,.1],[.2,.62],[.85,.62]],[[.62,.1],[.62,.92]]],
5:[[[.75,.12],[.3,.12],[.28,.45]].concat(arc(.45,.65,.28,.23,-120,140))],
6:[arc(.55,.45,.3,.38,-60,-200).concat(arc(.5,.7,.22,.2,180,540))],
7:[[[.2,.12],[.8,.12],[.42,.92]]],
8:[arc(.5,.3,.2,.2,90,-270).concat(arc(.5,.7,.24,.2,-90,270))],
9:[arc(.5,.3,.22,.2,0,-360).concat([[.72,.3],[.68,.92]])]};
for(const d in D){const r=NET.read(D[d]);console.log(d,'->',r.d,r.best.toFixed(2));}
// scale/offset invariance
const big=D[7].map(s=>s.map(p=>[p[0]*300+50,p[1]*120+900]));console.log('7 squashed ->',NET.read(big).d);
