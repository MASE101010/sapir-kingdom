import sys; sys.path[:0]=['/home/claude/sapir-kingdom/explainers/blender']
from cast import *; import time
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; t=time.time()
def soft(name,size,at,m,bev=.06,puff=0,rot=(0,0,0),seg=6):
    bpy.ops.mesh.primitive_cube_add(size=1,location=at,rotation=rot); o=bpy.context.object; o.scale=size; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); d=o.modifiers.new('b','BEVEL'); d.width=bev; d.segments=seg
    if puff: q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=3; d.width=bev*.6; d.segments=2
    o.data.materials.append(m); [p.__setattr__('use_smooth',True) for p in o.data.polygons]; return o
wood=mat('wood',(128,82,50),.5); sheet=mat('sheet',(226,232,238),.9,sheen=.3); pil=mat('pil',(248,246,240),.9,sheen=.3); wall=mat('wall',(150,176,186),.95); fl=mat('floor',(160,112,74),.45); rug=mat('rug',(206,112,78),1,sheen=.6); wh=mat('wh',(240,240,236),.6)
soft('floor',(8,8,.1),(0,0,-.05),fl,.001); soft('wall',(8,.1,3.4),(0,1.42,1.6),wall,.001); soft('rug',(2.8,1.7,.03),(0,-1.4,.012),rug,.012)
soft('frame',(1.72,2.16,.24),(0,.18,.20),wood,.03); soft('mat',(1.62,2.08,.26),(0,.16,.42),sheet,.07); soft('head',(1.78,.09,1.05),(0,1.30,.60),wood,.045)
for x in (-.38,.42):
    i,j=np.meshgrid(np.linspace(-1,1,61),np.linspace(-1,1,45),indexing='ij'); h=((1-np.abs(i)**2.6)*(1-np.abs(j)**2.6)).clip(0)**.45; dent=np.exp(-((i*.36+x+.33)**2+(j*.24)**2)/.013)*(x<0); wr=.004*np.sin(i*9+j*5)*np.sin(j*11-i*3)*(1-h*.6)
    q=lambda sg: np.stack([x+i*.36*(1-.06*j*j),.93+j*.25*(1-.05*i*i),.60+sg*(.078*h+wr*np.minimum(1,h*3))-(.045*dent if sg>0 else 0)],-1).reshape(-1,3); a_,b_=np.meshgrid(np.arange(60),np.arange(44),indexing='ij'); f_=np.stack([a_*45+b_,(a_+1)*45+b_,(a_+1)*45+b_+1,a_*45+b_+1],-1).reshape(-1,4)
    for sg in (1,-1): mk('pil',q(sg),f_ if sg>0 else f_[:,::-1],pil)
MT=.55
A_=Person(MAN,'sleep'); A_.mats(); A_.settle({**STAND,**grip(A_.v,(12,16,10)),'upperarm01.L':(14,44,0),'upperarm01.R':(14,-44,0),'lowerarm01.L':(0,8,0),'lowerarm01.R':(0,-8,0),'neck01':(10,0,0),'head':(0,0,-16)},Matrix.Translation((-.33,-.86,MT+.125))@Matrix.Rotation(math.radians(-90),4,'X')).draw(barefoot=True)
s=np.linspace(0,1,80); y=-.93+1.93*s; x=.10+.12*S01(s/.25)+.010*np.sin(s*8)+.02*S01((s-.8)/.2); P=np.stack([x,y,np.interp(y,(-1,.60,.74,.86,1.1),(MT+.043,MT+.046,MT+.120,MT+.160,MT+.165))],1)
S_=Python_(r=.052).mats(); S_.draw(P)
# window light and lamps
def area(loc,at,e,sz,c): l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=sz; l.color=c; o=bpy.data.objects.new('l',l); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(V(at)-V(loc)).to_track_quat('-Z','Y').to_euler()
area((-2.4,-.8,2.6),(0,.2,.6),95,.9,(1,.90,.76)); area((2.6,-1.6,2.2),(0,.3,.6),28,1.6,(.74,.86,1)); area((.6,1.2,2.9),(0,.3,.6),30,.8,(1,.95,.9))
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.42,.52,.62,1); W.node_tree.nodes['Background'].inputs[1].default_value=.45
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); S.collection.objects.link(co); S.camera=co; c.lens=40
S.render.engine='CYCLES'; S.cycles.samples=int(sys.argv[1]); S.cycles.use_denoising=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.image_settings.file_format='JPEG'
k=float(sys.argv[2])
for n,p,a,l in (('a',(.28,-1.75,3.05),(-.05,.10,.50),36),): co.location=p; co.rotation_euler=(V(a)-V(p)).to_track_quat('-Z','Y').to_euler(); c.lens=l; S.render.resolution_x,S.render.resolution_y=int(1080*k),int(1920*k); S.render.filepath=f'/home/claude/sapir-kingdom/out/hu/t6{n}.jpg'; bpy.ops.render.render(write_still=True)
print(time.time()-t)
