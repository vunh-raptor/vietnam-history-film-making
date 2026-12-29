"""Viet nut shader / geometry gon trong mot dong (dung chung cho moi canh)."""
import bpy, os
def hexl(h): return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in (int(h[q:q+2],16)/255 for q in(1,3,5)))
class NB:
    def __init__(z,t): z.t=t
    def n(z,ty,ins=None,**k):
        q=z.t.nodes.new(ty); [setattr(q,a,b) for a,b in k.items()]
        for a,b in (ins or {}).items(): z.set(q.inputs[a],b)
        return q
    def set(z,sk,v):
        if hasattr(v,'is_output'): z.t.links.new(v,sk)
        elif isinstance(v,(tuple,list)) and len(v)==3 and sk.type=='RGBA': sk.default_value=(*v,1)
        else: sk.default_value=v
    def m(z,op,a,b=0.,c=0.,cl=False): q=z.t.nodes.new('ShaderNodeMath'); q.operation=op; q.use_clamp=cl; [z.set(q.inputs[i],v) for i,v in enumerate((a,b,c))]; return q.outputs[0]
    def v(z,op,a,b=None,c=None,k=None):
        q=z.t.nodes.new('ShaderNodeVectorMath'); q.operation=op
        for i,x in enumerate((a,b,c)):
            if x is not None: z.set(q.inputs[i],x)
        if k is not None: z.set(q.inputs['Scale'],k)
        return q.outputs['Value'] if op in('LENGTH','DOT_PRODUCT','DISTANCE') else q.outputs[0]
    def ss(z,x,a,b,lo=0.,hi=1.):      # smoothstep; a>b thi dao chieu
        q=z.t.nodes.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; [z.set(q.inputs[i],v) for i,v in enumerate((x,a,b,lo,hi))]; return q.outputs[0]
    def mix(z,f,a,b,bt='MIX'): q=z.t.nodes.new('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type=bt; z.set(q.inputs[0],f); z.set(q.inputs[6],a if hasattr(a,'is_output') or len(a)==4 else (*a,1)); z.set(q.inputs[7],b if hasattr(b,'is_output') or len(b)==4 else (*b,1)); return q.outputs[2]
    def ramp(z,x,pts): q=z.t.nodes.new('ShaderNodeValToRGB'); e=q.color_ramp.elements; e[0].position,e[0].color=pts[0][0],(*pts[0][1],1); e[1].position,e[1].color=pts[-1][0],(*pts[-1][1],1); [setattr(e.new(p),'color',(*c,1)) for p,c in pts[1:-1]]; z.set(q.inputs[0],x); return q.outputs[0]
    def xyz(z,a): q=z.t.nodes.new('ShaderNodeSeparateXYZ'); z.set(q.inputs[0],a); return q.outputs
    def com(z,a,b,c): q=z.t.nodes.new('ShaderNodeCombineXYZ'); [z.set(q.inputs[i],x) for i,x in enumerate((a,b,c))]; return q.outputs[0]
    def noi(z,v,sc,dt=3.,ro=.5,di=0.,w=None):
        q=z.t.nodes.new('ShaderNodeTexNoise')
        if w is not None: q.noise_dimensions='4D'; z.set(q.inputs['W'],w)
        [z.set(q.inputs[a],b) for a,b in (('Vector',v),('Scale',sc),('Detail',dt),('Roughness',ro),('Distortion',di))]; return q
    def img(z,f,uv,cs='sRGB',it='Linear',ext='REPEAT',env=False,box=0):
        q=z.t.nodes.new('ShaderNodeTexEnvironment' if env else 'ShaderNodeTexImage'); q.image=bpy.data.images.load(f,check_existing=True); q.image.colorspace_settings.name=cs; q.image.alpha_mode='CHANNEL_PACKED'; q.interpolation=it
        if not env: q.extension=ext
        if box: q.projection='BOX'; q.projection_blend=box
        z.set(q.inputs[0],uv); return q.outputs[0]
    def grp(z,g,*a): q=z.t.nodes.new('ShaderNodeGroup'); q.node_tree=g; [z.set(q.inputs[i],v) for i,v in enumerate(a)]; return q.outputs
    def mxs(z,f,a,b): q=z.t.nodes.new('ShaderNodeMixShader'); z.set(q.inputs[0],f); z.t.links.new(a,q.inputs[1]); z.t.links.new(b,q.inputs[2]); return q.outputs[0]
def new_material(n): m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); return m,NB(t),o.inputs[0]
def value_group(name,cols,step=2):
    """cols: {ten: mang theo khung (n) hoac (n,3)} -> nhom nut xuat cac gia tri chay theo khung."""
    g=bpy.data.node_groups.new(name,'ShaderNodeTree'); o=g.nodes.new('NodeGroupOutput')
    for k,v in cols.items(): g.interface.new_socket(k,in_out='OUTPUT',socket_type='NodeSocketFloat' if v.ndim==1 else 'NodeSocketVector')
    for j,(k,v) in enumerate(cols.items()):
        n=len(v); fr=sorted(set(range(0,n,step))|{n-1})
        if v.ndim==1:
            q=g.nodes.new('ShaderNodeValue'); g.links.new(q.outputs[0],o.inputs[j])
            for i in fr: q.outputs[0].default_value=float(v[i]); q.outputs[0].keyframe_insert('default_value',frame=i+1)
        else:
            q=g.nodes.new('ShaderNodeCombineXYZ'); g.links.new(q.outputs[0],o.inputs[j])
            for i in fr:
                for c in range(3): q.inputs[c].default_value=float(v[i,c]); q.inputs[c].keyframe_insert('default_value',frame=i+1)
    return g
