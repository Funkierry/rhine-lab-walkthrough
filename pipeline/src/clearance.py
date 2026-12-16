"""Conservative distances used by the moving walk-through clearance test."""
import hashlib
import numpy as np

def sha(path):
 with path.open('rb') as fh:
  return hashlib.file_digest(fh,'sha256').hexdigest()

def dot(a,b):
 return np.einsum('...i,...i->...',a,b)

def seg2(pt,base,edge,d2):
 delta=pt-base
 t=np.clip(dot(delta,edge)/np.maximum(d2,1e-40),0.,1.)
 err=delta-edge*t[...,None]
 return dot(err,err)

def triangle_distances(queries,tris):
 # Distance to the face when the orthogonal projection is inside;
 # otherwise distance to the three finite edges. Degenerate faces are segments or points.
 q=np.asarray(queries,dtype=np.float64)[:,None,:]
 a,b,c=np.moveaxis(np.asarray(tris,dtype=np.float64),1,0)
 u=b-a;v=c-a;w=q-a
 n=np.cross(u,v);nn=dot(n,n)
 s=dot(w,np.cross(v,n));t=dot(w,np.cross(n,u))
 inside=(s>=0)&(t>=0)&(s+t<=nn)&(nn>1e-38)
 plane=dot(w,n)**2/np.maximum(nn,1.e-38)
 edge=seg2(q,a,u,dot(u,u))
 edge=np.minimum(edge,seg2(q,a,v,dot(v,v)))
 edge=np.minimum(edge,seg2(q,b,c-b,dot(c-b,c-b)))
 return np.sqrt(np.where(inside,plane,edge))

def test_distance():
 # Faces, edge, vertex, collinear and collapsed triangles.
 t=np.array([[[0,0,0],[1,0,0],[0,1,0]],[[0,0,0],[1,0,0],[0,0,0]],[[0,0,0]]*3])
 d=triangle_distances([[.25,.25,.5],[1,1,0],[-1,-1,0],[0,0,0]],t)
 np.testing.assert_allclose(d,np.sqrt([[.25,.3125,.375],[.5,1,2],[2,2,2],[0,0,0]]),atol=1e-12)


if __name__=='__main__':
 test_distance()
 print('Triangle distance checks passed.')
