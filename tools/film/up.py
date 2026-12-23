# Real-ESRGAN x4plus, rebuilt as ONNX by hand (no torch), tiled, then halved -> clean 2x
import zipfile,pickle,io,numpy as np,onnx,cv2,sys,time,os
from onnx import helper as H,TensorProto as T,numpy_helper as N
import onnxruntime as ort
def load(p):
    z=zipfile.ZipFile(p); root=[n for n in z.namelist() if n.endswith('data.pkl')][0][:-8]
    class U(pickle.Unpickler):
        def persistent_load(s,pid): return np.frombuffer(z.read(root+'data/'+pid[2]),np.float32)
        def find_class(s,m,n):
            if n=='_rebuild_tensor_v2': return lambda st,off,size,stride,*a: st[off:off+int(np.prod(size))].reshape(size)
            if n=='OrderedDict': import collections; return collections.OrderedDict
            return lambda *a,**k: None
    d=U(io.BytesIO(z.read(root+'data.pkl'))).load(); return d.get('params_ema') or d['params']
if not os.path.exists('models/x4.onnx'):
    w=load('models/x4plus.pth'); nodes=[];init=[];c=[0]
    def nm(): c[0]+=1; return f't{c[0]}'
    def conv(x,k):
        for s in('weight','bias'): init.append(N.from_array(np.array(w[f'{k}.{s}']),f'{k}.{s}'))
        o=nm(); nodes.append(H.make_node('Conv',[x,f'{k}.weight',f'{k}.bias'],[o],kernel_shape=[3,3],pads=[1,1,1,1])); return o
    def op(t,i,**a): o=nm(); nodes.append(H.make_node(t,i,[o],**a)); return o
    init.append(N.from_array(np.float32(.2),'p2')); init.append(N.from_array(np.float32([1,1,2,2]),'sc'))
    lr=lambda x: op('LeakyRelu',[x],alpha=.2)
    def rdb(x,k):
        f=[x]
        for i in range(1,5): f.append(lr(conv(op('Concat',f,axis=1) if len(f)>1 else x,f'{k}.conv{i}')))
        return op('Add',[op('Mul',[conv(op('Concat',f,axis=1),f'{k}.conv5'),'p2']),x])
    f0=conv('in','conv_first'); x=f0
    for b in range(23):
        y=x
        for r in(1,2,3): y=rdb(y,f'body.{b}.rdb{r}')
        x=op('Add',[op('Mul',[y,'p2']),x])
    x=op('Add',[conv(x,'conv_body'),f0]); up=lambda x: op('Resize',[x,'','sc'],mode='nearest',nearest_mode='floor',coordinate_transformation_mode='asymmetric')
    x=lr(conv(up(x),'conv_up1')); x=lr(conv(up(x),'conv_up2')); x=conv(lr(conv(x,'conv_hr')),'conv_last')
    g=H.make_graph(nodes,'g',[H.make_tensor_value_info('in',T.FLOAT,[1,3,None,None])],[H.make_tensor_value_info(x,T.FLOAT,None)],init)
    m=H.make_model(g,opset_imports=[H.make_opsetid('',17)]); m.ir_version=9; onnx.save(m,'models/x4.onnx')
o=ort.SessionOptions(); o.intra_op_num_threads=2; s=ort.InferenceSession('models/x4.onnx',o); P='/home/claude/tow-guys-/public/'
for src,(x0,y0,x1,y1),out in ((P+'images/tow1.jpg',(120,390,1420,870),'u_tow1.png'),(P+'images/hero-bg.jpg',(70,270,1560,920),'u_night.png'),(P+'images/tow6.jpg',(20,340,1596,910),'u_tow6.png')):
    im=cv2.imread(src)[:,:,::-1].astype(np.float32)/255; h,w=im.shape[:2]; R=np.zeros(((y1-y0)*4,(x1-x0)*4,3),np.float32); t0=time.time(); TS=240; PD=12
    for ty in range(y0,y1,TS):
        for tx in range(x0,x1,TS):
            ey,ex=min(ty+TS,y1),min(tx+TS,x1); a,b=max(ty-PD,0),max(tx-PD,0); c_,d=min(ey+PD,h),min(ex+PD,w)
            r=s.run(None,{'in':im[a:c_,b:d].transpose(2,0,1)[None]})[0][0].transpose(1,2,0)
            R[(ty-y0)*4:(ey-y0)*4,(tx-x0)*4:(ex-x0)*4]=r[(ty-a)*4:(ty-a)*4+(ey-ty)*4,(tx-b)*4:(tx-b)*4+(ex-tx)*4]
    R=cv2.resize(R.clip(0,1),((x1-x0)*2,(y1-y0)*2),interpolation=cv2.INTER_AREA); cv2.imwrite(out,(R[:,:,::-1]*255).round().astype(np.uint8)); print(out,round(time.time()-t0),'s',flush=True)
