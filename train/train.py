import gzip, sys, json, base64, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
d=sys.argv[1]
def imgs(f):
    return np.frombuffer(gzip.open(f).read(),np.uint8,offset=16).reshape(-1,1,28,28)
def labs(f):
    return np.frombuffer(gzip.open(f).read(),np.uint8,offset=8)
Xtr=torch.tensor(imgs(d+'/train-images-idx3-ubyte.gz').copy()).float()/255
ytr=torch.tensor(labs(d+'/train-labels-idx1-ubyte.gz').copy()).long()
Xte=torch.tensor(imgs(d+'/t10k-images-idx3-ubyte.gz').copy()).float()/255
yte=torch.tensor(labs(d+'/t10k-labels-idx1-ubyte.gz').copy()).long()
torch.manual_seed(0); torch.set_num_threads(2)
class Net(nn.Module):
    def __init__(s):
        super().__init__()
        s.c1=nn.Conv2d(1,8,3); s.c2=nn.Conv2d(8,16,3); s.f1=nn.Linear(400,64); s.f2=nn.Linear(64,10)
    def forward(s,x):
        x=F.max_pool2d(F.relu(s.c1(x)),2); x=F.max_pool2d(F.relu(s.c2(x)),2)
        return s.f2(F.relu(s.f1(x.flatten(1))))
def aug(x):
    n=x.shape[0]
    a=(torch.rand(n)-.5)*2*0.26; sc=0.8+torch.rand(n)*0.4; sh=(torch.rand(n)-.5)*0.5
    asp=0.85+torch.rand(n)*0.3
    th=torch.zeros(n,2,3)
    th[:,0,0]=torch.cos(a)*sc*asp; th[:,0,1]=-torch.sin(a)*sc+sh; th[:,1,0]=torch.sin(a)*sc; th[:,1,1]=torch.cos(a)*sc
    th[:,:,2]=(torch.rand(n,2)-.5)*2*0.12
    x=F.grid_sample(x,F.affine_grid(th,x.shape,align_corners=False),align_corners=False)
    r=torch.rand(n,1,1,1)
    dil=F.max_pool2d(x,3,1,1); ero=-F.max_pool2d(-x,2,1,1)[:,:,:28,:28] if False else -F.max_pool2d(-F.pad(x,(0,1,0,1)),2,1)
    x=torch.where(r<0.25,dil,torch.where(r>0.85,ero,x))
    return x.clamp(0,1)
m=Net(); opt=torch.optim.Adam(m.parameters(),2e-3); E=10
sched=torch.optim.lr_scheduler.OneCycleLR(opt,4e-3,total_steps=E*(60000//128+1))
for e in range(E):
    p=torch.randperm(60000); m.train()
    for i in range(0,60000,128):
        idx=p[i:i+128]; loss=F.cross_entropy(m(aug(Xtr[idx])),ytr[idx])
        opt.zero_grad(); loss.backward(); opt.step(); sched.step()
    m.eval()
    with torch.no_grad(): acc=(m(Xte).argmax(1)==yte).float().mean().item()
    print(e,round(acc,4),flush=True)
out={}
for k,v in m.state_dict().items():
    a=v.numpy().astype(np.float32).ravel(); s=float(np.abs(a).max())/127
    q=np.clip(np.round(a/s),-127,127).astype(np.int8)
    out[k]={'s':s,'d':base64.b64encode(q.tobytes()).decode()}
json.dump(out,open('w.json','w'))
json.dump({'x':(Xte[:500]*255).round().int().flatten(1).tolist(),'y':yte[:500].tolist()},open('test.json','w'))
