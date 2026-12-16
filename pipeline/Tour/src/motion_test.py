from layout import *
from encode import FF,FP,sha
import subprocess as sp
from PIL import Image,ImageDraw
def evaluate():
 motion=dict(np.load(W/'motion.npz'));path=W/'check'/'Route_960p30.mp4'
 raw=sp.check_output([FF,'-v','error','-xerror','-i',str(path),'-vf','scale=160:90:flags=area','-pix_fmt','gray','-f','rawvideo','-'])
 x=np.frombuffer(raw,'u1').reshape(-1,90,160)
 assert len(x)==7200
 delta=np.zeros(7200)
 for i in range(1,7200):delta[i]=np.abs(x[i].astype('i2')-x[i-1]).mean()
 luma=x.mean(axis=(1,2))
 seams=motion['cuts'][1:-1]//4
 print('SEAMS',np.round(delta[seams],3),'MAX',[(int(i),round(delta[i],1),round(i/30.,2)) for i in np.argsort(-delta)[:8]])
 print('min',luma[30:-56].min(),'max',luma.max())
 jdump(W/'proof.json',dict(sha=sha(path),seams=delta[seams].tolist(),average=delta.mean(),peak=delta.max(),peak_at=np.argmax(delta).item()/30,luma=[float(luma[30:-56].min()),float(luma.max())]))
 np.savetxt(W/'check'/'pre_motion.csv',np.c_[np.arange(7200),luma,delta],fmt=['%d','%.5f','%.5f'],delimiter=',',header='frame0,luminance,absolute_change',comments='')
if __name__=='__main__':evaluate()
