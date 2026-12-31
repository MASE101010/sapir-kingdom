import sys; sys.path[:0]=['/home/claude/sapir-kingdom/out/hu','/home/claude/sapir-kingdom/explainers/blender']
from cast import *; from t3 import scene
bpy.ops.wm.read_factory_settings(use_empty=True)
for i,(a,f) in enumerate(((0,'smile'),(-38,'calm'),(-90,'calm'),(-180,'calm'))):
    P=Person.__new__(Person); P.c=MAN; P.v,P.ey=person(MAN['shape'],**MAN['kw']); P.set_face(f); P.mats(); P.G=[]; G=np.array(Matrix.Translation((i*.36,0,-P.H.c[2]+1.6))@Matrix.Rotation(math.radians(-a),4,'Z')); P.M=np.tile(G,(len(BONES),1,1)); P.ts=P.tt=lambda w:np.where(w[:,2]<P.H.c[2]-.22,1,-1.); P.tc=None; P.draw(barefoot=True)
scene([(0,(.54,0,1.6),3.2,85)],'/home/claude/sapir-kingdom/out/hu/t8',(2000,760),40)
