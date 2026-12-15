/* ---------- handwriting reader: small neural net, runs on the device ---------- */
var NET=(function(){
  function b64(s){var b=atob(s),a=new Int8Array(b.length);for(var i=0;i<b.length;i++)a[i]=(b.charCodeAt(i)<<24)>>24;return a;}
  function L(o){var q=b64(o.d),f=new Float32Array(q.length);for(var i=0;i<q.length;i++)f[i]=q[i]*o.s;return f;}
  var w={};Object.keys(WEIGHTS).forEach(function(k){w[k]=L(WEIGHTS[k]);});
  function conv(x,C,H,W,wt,b,O){
    var h=H-2,ww=W-2,out=new Float32Array(O*h*ww);
    for(var o=0;o<O;o++)for(var y=0;y<h;y++)for(var xx=0;xx<ww;xx++){
      var s=b[o];
      for(var c=0;c<C;c++)for(var ky=0;ky<3;ky++)for(var kx=0;kx<3;kx++)
        s+=x[(c*H+y+ky)*W+xx+kx]*wt[((o*C+c)*3+ky)*3+kx];
      out[(o*h+y)*ww+xx]=s>0?s:0;
    }
    return out;
  }
  function pool(x,C,H,W){
    var h=H>>1,ww=W>>1,out=new Float32Array(C*h*ww);
    for(var c=0;c<C;c++)for(var y=0;y<h;y++)for(var xx=0;xx<ww;xx++){
      var i=(c*H+2*y)*W+2*xx;
      out[(c*h+y)*ww+xx]=Math.max(x[i],x[i+1],x[i+W],x[i+W+1]);
    }
    return out;
  }
  function fc(x,wt,b,I,O,relu){
    var out=new Float32Array(O);
    for(var o=0;o<O;o++){var s=b[o];for(var i=0;i<I;i++)s+=x[i]*wt[o*I+i];out[o]=relu&&s<0?0:s;}
    return out;
  }
  function forward(img){
    var x=pool(conv(img,1,28,28,w["c1.weight"],w["c1.bias"],8),8,26,26);
    x=pool(conv(x,8,13,13,w["c2.weight"],w["c2.bias"],16),16,11,11);
    x=fc(fc(x,w["f1.weight"],w["f1.bias"],400,64,true),w["f2.weight"],w["f2.bias"],64,10,false);
    var m=Math.max.apply(null,x),z=0,p=[],i;
    for(i=0;i<10;i++){p.push(Math.exp(x[i]-m));z+=p[i];}
    for(i=0;i<10;i++)p[i]/=z;
    return p;
  }
  /* strokes: list of [[x,y],...] in any units. Returns 28x28 image laid out like the training digits. */
  function raster(strokes){
    var x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;
    strokes.forEach(function(s){s.forEach(function(p){x0=Math.min(x0,p[0]);x1=Math.max(x1,p[0]);y0=Math.min(y0,p[1]);y1=Math.max(y1,p[1]);});});
    var size=Math.max(x1-x0,y1-y0);if(!(size>0))return null;
    var sc=20/size,ox=14-(x0+x1)/2*sc,oy=14-(y0+y1)/2*sc,segs=[];
    strokes.forEach(function(s){
      if(s.length===1)segs.push([s[0][0]*sc+ox,s[0][1]*sc+oy,s[0][0]*sc+ox,s[0][1]*sc+oy]);
      for(var i=1;i<s.length;i++)segs.push([s[i-1][0]*sc+ox,s[i-1][1]*sc+oy,s[i][0]*sc+ox,s[i][1]*sc+oy]);
    });
    var img=new Float32Array(784),mx=0,my=0,mt=0,px,py;
    for(py=0;py<28;py++)for(px=0;px<28;px++){
      var cx=px+.5,cy=py+.5,best=1e9;
      for(var j=0;j<segs.length;j++){
        var g=segs[j],dx=g[2]-g[0],dy=g[3]-g[1],l=dx*dx+dy*dy,t=l?((cx-g[0])*dx+(cy-g[1])*dy)/l:0;
        t=t<0?0:t>1?1:t;
        var ex=g[0]+t*dx-cx,ey=g[1]+t*dy-cy,dd=ex*ex+ey*ey;
        if(dd<best)best=dd;
      }
      var v=1.9-Math.sqrt(best);v=v<0?0:v>1?1:v;
      img[py*28+px]=v;mx+=v*cx;my+=v*cy;mt+=v;
    }
    if(!mt)return null;
    var sx=Math.round(14-mx/mt),sy=Math.round(14-my/mt);
    if(!sx&&!sy)return img;
    var out=new Float32Array(784);
    for(py=0;py<28;py++)for(px=0;px<28;px++){
      var qx=px-sx,qy=py-sy;
      if(qx>=0&&qx<28&&qy>=0&&qy<28)out[py*28+px]=img[qy*28+qx];
    }
    return out;
  }
  function read(strokes){
    var img=raster(strokes);if(!img)return null;
    var p=forward(img),d=0;for(var i=1;i<10;i++)if(p[i]>p[d])d=i;
    return{d:d,best:p[d],p:p};
  }
  return{forward:forward,raster:raster,read:read};
})();
