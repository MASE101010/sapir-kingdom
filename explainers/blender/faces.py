import sys; sys.path[:0]=['/home/claude/sapir-kingdom/out/hu','/home/claude/sapir-kingdom/explainers/blender']
from cast import *; from t3 import scene
bpy.ops.wm.read_factory_settings(use_empty=True)
faces=['smile','worry','shock','sleep']
for i,f in enumerate(faces):
    for j,c in enumerate((MAN,VET)):
        P=Person.__new__(Person); P.c=c; P.v,P.ey=person(c['shape'],**c['kw']); P.set_face(f); P.mats(); P.G=[]; P.M=np.tile(np.eye(4),(len(BONES),1,1)); P.M[:,0,3]=i*.36; P.M[:,2,3]=-j*.42-P.H.c[2]+1.7; P.ts=P.tt=lambda w:np.where(w[:,2]<P.H.c[2]-.23,1,-1.); P.tc=None; P.draw(barefoot=True)
scene([(0,(.54,0,1.48),3.2,85)],'/home/claude/sapir-kingdom/out/hu/t7',(1600,1000),16)
