"""Egress, roof bearings and millimetre-size finish details for the court."""
import bpy
from math import pi
import bridges
from forms import mat,Vector
def thresholds(g):
    g.group('SITE   09 · 树庭门拱与桥头接缝')
    p=bridges._finish(0)
    m=mat('RL | Eggshell porcelain','e2e1dc',.32,.065,kind=1)
    B=g.box
    for x,y,a in ((0,-23.6,0),(7.6,21.8,pi)):
        g.push((x,y,0),a)
        for i in (-1,1):
            lo=Vector((i*2.52,1.027,.032));hi=Vector((i*2.238,.69,4.26))
            B('Flanking pier',(lo+hi)*.5,(.44,.68,(hi-lo).length+.04),m,.067,(hi-lo).to_track_quat('Z','Y'))
            B('Bronze foundation',(lo.x,lo.y,.067),(.471,.748,.163),p.brass,.018)
            B('Spring line',(i*2.026,.247,1.697),(.107,.454,3.391),p.pale,.026)
            B('Slit',(i*1.998,.477,1.75),(.021,.012,2.67),p.band,.003)
        B('Cross head',(0,.664,3.85),(4.934,.757,.725),m,.098)
        B('Dark reveal',(0,.68,3.45),(4.29,.539,.094),p.dark,.019)
        B('Arch lens',(0,.798,3.394),(3.725,.172,.022),p.glow,.004)
        g.pop()
    g.push((9.23,14.65,4.985),pi/2)
    for u in [-1,1]:
        B('Bridge receiver',(u*1.937,.026,1.64),(.194,.28,3.284),m,.026)
        B('End grain',(u*1.866,.172,1.608),(.026,.018,3.176),p.brass,.003)
    B('Upper gate transom',(0,0,3.345),(4.07,.384,.374),m,.037)
    B('Deep reveal',(0,.064,3.144),(3.71,.156,.051),p.steel,.007)
    B('Trim light',(0,.073,3.116),(3.489,.082,.013),p.glow,.003)
    g.pop()
def texture():
    # Physically scaled procedural roughness. Shared coordinates are local to each part.
    for m in bpy.data.materials:
        kind=m.get('kind',0)
        if kind not in (1,2,3,4) or m.get('glass',0)>.03 or not m.node_tree:continue
        links=m.node_tree.links;nodes=m.node_tree.nodes
        bs=next((n for n in nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not bs or bs.inputs['Base Color'].is_linked or bs.inputs['Emission Strength'].default_value>.3:continue
        def node(key,x,y):
            n=nodes.new(key);n.location=(bs.location.x+x,bs.location.y+y);return n
        tex=node('ShaderNodeTexCoord',-1110,20)
        scale=node('ShaderNodeVectorMath',-907,20);scale.operation='MULTIPLY'
        scale.inputs[1].default_value={1:(69.,69.,69.),2:(31.,38.,2.1),3:(4.,4.,4.),4:(136.,136.,4.)}[kind]
        links.new(tex.outputs['Object'],scale.inputs[0])
        noise=node('ShaderNodeTexNoise',-692,20)
        noise.inputs['Scale'].default_value=1.;noise.inputs['Detail'].default_value=3.
        noise.inputs['Roughness'].default_value=.65
        links.new(scale.outputs[0],noise.inputs[0])
        rgb=tuple(bs.inputs['Base Color'].default_value[:3]);variation={1:.067,2:.46,3:.21,4:.105}[kind]
        c=node('ShaderNodeValToRGB',-397,240)
        for idx,stop in enumerate(c.color_ramp.elements):
            stop.position=.202+.596*idx
            stop.color=(*(min(1,max(.0001,k*(1+variation*(idx*2-1)))) for k in rgb),1)
        links.new(noise.outputs[0],c.inputs[0]);links.new(c.outputs[0],bs.inputs['Base Color'])
        surface=node('ShaderNodeBump',-313,-150);surface.inputs['Strength'].default_value=.24
        surface.inputs['Distance'].default_value={1:.00064,2:.0023,3:.002,4:.00032}[kind]
        links.new(noise.outputs[0],surface.inputs['Height']);links.new(surface.outputs[0],bs.inputs['Normal'])
        if kind==4 and bs.inputs.get('Anisotropic IOR Level'):bs.inputs['Anisotropic IOR Level'].default_value=.255
def envelope(g):
    """Re-form three scenery edges which are visible from the roof cameras."""
    import numpy as np
    sc=bpy.context.scene
    bpy.context.view_layer.update()
    for ob in list(sc.objects):
        if ob.type!='MESH':continue
        tall=ob.name.startswith(('入口侧塔','转角钢梁','深门廊','压制铝翼','暗缝'))
        leaves=ob.name.startswith('Palm /') and ob.parent and ob.parent.name.startswith('R10 ')
        if not (tall or leaves):continue
        m=np.array(ob.matrix_world)
        if tall and (not ob.parent or not ob.parent.name.startswith('R03 ')):continue
        if ob.data.users>1:ob.data=ob.data.copy()
        me=ob.data
        xyz=np.zeros((len(me.vertices),3),'f');me.vertices.foreach_get('co',xyz.ravel())
        p=xyz@m[:3,:3].T+m[:3,3]
        if leaves:
            for axis,c,width in [(0,-16.15,15.45),(1,87.08,17.35)]:
                v=p[:,axis]-c
                ix=np.abs(v)>width
                p[ix,axis]=c+np.sign(v[ix])*(width+.51*np.tanh((np.abs(v[ix])-width)/.51))
        else:
            h=p[:,2];ix=h>9.34
            h[ix]=9.34+.078*(h[ix]-9.34)
        loc=(p-m[:3,3])@np.linalg.inv(m[:3,:3]).T
        me.vertices.foreach_set('co',np.ascontiguousarray(loc,'f').ravel());me.update()
    g.group('SITE   10 · 入口门楼与侧翼外墙')
    p=bridges._finish(0);B=g.box
    mat1=mat('Frontage / Limestone','d4cbb1',.39,.14,.025,kind=3)
    mat2=mat('Frontage / Shadowbox','334643',.224,.37,.028,kind=9)
    mat3=mat('Frontage / Stucco','a2937a',.576,.025,.021,kind=3)
    # The old street tower was a film flat. Commit its edge to a lintel, infill and canopy.
    for x,w in [(-7.516,10.15),(2.141,.26)]:
        B('Pier return',(x,-27.284,1.507),(w,.146,4.20),mat3,.012)
    B('Entry upper return',(-5.2,-27.25,8.038),(14.96,.196,9.212),mat3,.014)
    B('Bridgehouse east wall',(2.23,-28.23,8.122),(.22,2.48,9.372),mat1,.024)
    B('Upper pavilion lid',(-5.2,-28.184,12.779),(15.56,3.21,.276),mat1,.054)
    B('Pavilion setback',(-5.2,-28.185,12.947),(15.01,2.679,.082),p.steel,.021)
    B('Solar cap',(-5.2,-28.217,13.012),(14.38,2.273,.086),mat2,.011)
    for j in range(15):
        B('Folded mullion',(-12.21+j,-28.22,13.095),(.115,2.36,.102),p.brass,.006)
    for yy in [-27.109,-29.559]:
        for zz in [5.63,8.505,11.404]:
            B('Sun break',(-5.2,yy,zz),(15.086,.252,1.88),mat2,.013)
            B('White horizontal fin',(-5.2,yy,zz+.965),(15.249,.46,.149),mat1,.023)
        for j in range(22):
            x=-12.476+j*.694
            B('Pavilion brise soleil',(x,yy,8.515),(.109,.147 if yy>-28 else .511,7.919),mat1,.015)
    # Outside faces stop at the main laboratory's glass cross passage.
    for x,y,w,d,h in [(57.56,80.41,32.3,21.97,10.477),(-16.15,87.08,32.50,36.55,10.973)]:
        for side in [-1,1]:
            yo=y+side*d/2
            # Doors between the planted meeting hall and the branch have a recessed soffit.
            v=4.038 if x<0 and side==-1 else -.537
            B('Limestone outer wall',(x,yo,(h+v)/2),(w,.16,h-v),mat1,.015)
            B('Sunlit clerestory',(x,yo+side*.101,h-2.151),(w-.74,.099,2.774),mat2,.01)
            B('Canopy blade',(x,yo+side*.184,h-3.572),(w+.13,.55,.139),mat3,.009)
            for k in range(23):
                B('Bronze louvre',(x+(k-11)*(w-.688)/22,yo+side*.22,h-2.23),(.135,.293,3.018),p.brass if k%4==0 else mat1,.016)
            if x>0:
                for a in [-1,1]:
                    B('Service insert',(x+a*w*.5,y+side*(d/4+1.208),4.928),(.236,d*.5-2.361,11.087),mat3,.024)
        for a in [-1,1]:
            B('Cross-fin',(x+a*w*.5,y,h-1.106),(.408,d+.146,1.308),mat1,.022)
    nodes=sc.world.node_tree
    if nodes:
        bg=next((n for n in nodes.nodes if n.type=='BACKGROUND'),None)
        if bg:
            bg.inputs[0].default_value=(.546,.644,.785,1);bg.inputs[1].default_value=1.05
    sun=bpy.data.lights.get('South west daylight')
    if sun:sun.energy=4.43;sun.angle=.18
