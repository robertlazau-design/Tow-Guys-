import sys,cv2,numpy as np,onnxruntime as ort,time
def run(src,box,out,sess):
    im=cv2.imread(src); x0,y0,x1,y1=box; c=im[y0:y1,x0:x1][:,:,::-1]
    t=cv2.resize(c,(1024,1024),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    t=((t-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    r=sess.run(None,{sess.get_inputs()[0].name:t})[-1][0,0]; r=1/(1+np.exp(-r)) if r.min()<0 or r.max()>1 else r
    m=cv2.resize(r,(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC).clip(0,1)
    full=np.zeros(im.shape[:2],np.float32); full[y0:y1,x0:x1]=m; cv2.imwrite(out,(full*255).astype(np.uint8)); return full
o=ort.SessionOptions(); o.intra_op_num_threads=2; o.enable_mem_pattern=False; o.enable_cpu_mem_arena=False
s=ort.InferenceSession('models/birefnet.onnx',o,providers=['CPUExecutionProvider'])
P='/home/claude/tow-guys-/public/'
for src,box,out in ((P+'images/tow1.jpg',(90,370,1440,900),'b_tow1.png'),(P+'images/tow6.jpg',(0,330,1600,930),'b_tow6.png'),(P+'images/hero-bg.jpg',(40,240,1560,900),'b_night.png')):
    t=time.time(); run(src,box,out,s); print(out,round(time.time()-t,1),'s',flush=True)
