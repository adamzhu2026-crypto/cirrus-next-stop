"""Verify the native CIRRUS timeline. Blender 4.5.18 LTS, no add-ons."""
import bpy, os, sys, json, math, hashlib, csv, struct
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
root=Path(bpy.data.filepath).resolve().parents[1]
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
alter=argv[0] if len(argv)==1 and argv[0].startswith('test-') else ''
def ok(b,m):
    if not b:raise RuntimeError(m)
    print('PASS',m,flush=True)
if alter=='test-cut':s.timeline_markers.remove(s.timeline_markers[1])
if alter=='test-format':s.render.image_settings.color_depth='8'
if alter=='test-short':s.frame_end=472
if alter=='test-grip':bpy.data.objects['RIN . grip.R'].location.y+=.2
if alter=='test-door':bpy.data.objects['GATE_L'].animation_data_clear()
if alter=='test-train':bpy.data.objects['CARAVAN'].animation_data_clear()
if alter=='test-board':bpy.data.objects['NEXT_BOARD'].animation_data_clear()
ok(s.name.startswith('CIRRUS') and bpy.app.version[:2]==(4,5) and s.frame_start==1 and s.frame_end==720 and s.render.fps==24 and s.render.fps_base==1 and s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1,'01 timeline and units')
im=s.render.image_settings
print('SETTINGS',im.file_format,im.color_depth,im.color_mode,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.engine,s.eevee.taa_render_samples,s.view_settings.view_transform,s.render.filepath,flush=True)
ok(im.file_format=='PNG' and im.color_depth=='16' and im.color_mode=='RGB' and (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1280,720,100) and s.render.engine=='BLENDER_EEVEE_NEXT' and s.eevee.taa_render_samples==8 and s.view_settings.view_transform=='Standard' and s.render.filepath.replace(chr(92),"/")=='//../04_render/SH01/####','02 RGB16 and EEVEE settings')
ok(not bpy.data.libraries and not list(bpy.utils.blend_paths(absolute=False,packed=False)) and not any(a.animation_data and len(a.animation_data.drivers) for a in s.objects) and not any(z.type in {'CLOTH','SOFT_BODY','FLUID','NODES','DYNAMIC_PAINT'} for o in s.objects for z in o.modifiers) and not s.rigidbody_world,'03 self contained and keyed')
shots=list(csv.DictReader((root/'shotlist.csv').open(encoding='utf8')))
markers=sorted(s.timeline_markers,key=lambda m:m.frame)
ok(len(shots)==len(markers)==4 and len(bpy.data.cameras)==4 and all(m.frame==i*180+1 and m.camera and m.camera.name==r['camera'] and m.name.startswith(r['shot']) and int(r['frame_in'])==m.frame and int(r['frame_out'])==m.frame+179 and m.camera.animation_data for i,(m,r) in enumerate(zip(markers,shots))),'04 bound cameras vs shotlist')
def byname(n):return s.objects[n]
a=byname('RIG_RIN')
ok(len(bpy.data.armatures)==1 and len(a.pose.bones)==15 and a.animation_data and sum(1 for b in a.pose.bones if b.parent)==14 and sum(1 for x in s.objects if x.parent==a and x.parent_type=='BONE')==15 and byname('TICKET').parent==byname('RIN . grip.L') and byname('PALM_HERE').parent==byname('BOT_SIGN') and byname('BOT_FACE').parent==byname('BOT_MAST'),'05 15-bone passenger, ticket and articulated robot')
def loc(n):return byname(n).matrix_world.translation
def degdiff(u,v):
    d=math.degrees(u.rotation_difference(v).angle)
    return min(d,360-d)
palms=[];body=[];blinks=[];steps=[];turns=[];schedule=[];lights=[];speeds=[];read=[];floor=[];seps=[]
reach=[];door=[];train=[];view=[];camturn=[];vis=[];snap=[];deck=[];air=[];board=[];bot=[];rods=[]
start=[m.frame for m in markers]
lastq=[];previous=[]
for f in range(1,721):
    s.frame_set(f);i=(f-1)//180
    c=s.camera
    if c!=markers[i].camera:raise RuntimeError('camera at '+str(f))
    if f==start[i] or f==start[i]+179:snap.append(c.matrix_world.translation.copy())
    cq=c.matrix_world.to_quaternion()
    if f not in start:camturn.append((degdiff(cq,cqprev),f))
    cqprev=cq.copy()
    def screen(n):
        v=world_to_camera_view(s,c,loc(n))
        return (n,f,v.z>0 and .015<v.x<.985 and .018<v.y<.982,v.x,v.y)
    vis.append(screen('RIN . head'))
    if f>=246:vis.append(screen('BOT_FACE'))
    if 296<=f<=455:vis.append(screen('BOT_SIGN'))
    if 567<=f<=680:vis.append(screen('NEXT_BOARD'))
    if 249<=f<=302:vis.extend([screen('GATE_L'),screen('GATE_R')])
    palm=(loc('RIN . grip.R')-loc('PALM_HERE')).length
    if 296<=f<=455:palms.append((palm,f))
    hand=loc('RIN . grip.R')
    head=loc('RIN . head')
    face=loc('BOT_FACE')
    hips=loc('RIN . hips')
    disc=loc('BOT_SIGN')
    reach.append(palm);seps.append(((head-face).length,(head-disc).length,f))
    body.append(hips.copy());bot.append(loc('BOT_RAIL').copy())
    door.append((loc('GATE_R')-loc('GATE_L')).length-.824)
    train.append(loc('CARAVAN').x)
    board.append(byname('NEXT_BOARD').scale.x)
    air.append(loc('SKIFF_A').x)
    rods.append(byname('PISTON').scale.z)
    for q in ['.L','.R']:
        shoe=byname('RIN . shoe'+q).matrix_world
        floor.append((min((shoe@Vector((x,0,-.101))).z for x in [-.108,.201]),f,q))
        deck.append((1.08-shoe.translation.y,f,q))
    ls=[b.matrix.to_quaternion() for b in a.pose.bones]
    xyz=[a.matrix_world@b.head for b in a.pose.bones]
    if lastq:
        turns.extend((degdiff(q1,q0),f,j)for j,(q1,q0)in enumerate(zip(ls,lastq)))
        steps.extend(((v-u).length,f,j)for j,(v,u)in enumerate(zip(xyz,previous)))
    lastq=ls;previous=xyz
    if f in [1,181,208,257,273,296,298,312,361,405,455,491,541,601,720]:
        read.append([f,c.name,*[round(x,6)for x in [hips.x,face.x,palm,door[-1],train[-1],board[-1]]]])
print('META',len(s.objects),len(bpy.data.materials),len(bpy.data.actions),len(vis),[r for r in vis if not r[2]][:3],sum(not r[2]for r in vis),flush=True)
print('CATCH',len(palms),max(palms),reach[281],reach[495],min(rods),max(rods),flush=True)
print('EXTREMES',min(floor),min(deck),min(seps),min((d[1],d[2])for d in seps),max(camturn),min(door),max(door),flush=True)
print('JERK',max(turns),max(steps),flush=True)
print('READ',read,flush=True)
ok(len(palms)==160 and max(palms)[0]<.00003 and reach[281]>.12 and reach[495]>.38,'06 160 palm to stop-disc contacts f296 through f455')
ok(door[204]>1.60 and .4<door[258]<.88 and abs(door[297])<.00002 and max(abs(x)for x in door[297:])<.00003 and all(y<=x+.00001 for x,y in zip(door,door[1:])),'07 powered sliding doors close at f298 and remain shut')
ok(body[297].x-body[0].x>18.7 and body[297].x-body[204].x>6.48 and max(p.x for p in body)<-.57 and bot[0].x-bot[273].x>1.19 and max(rods)-min(rods)>.145,'08 run, intercept, telescopic arm and platform stop')
ok(all(x[2] for x in vis) and all((snap[i]-snap[i+1]).length>.83 for i in range(0,8,2)) and max(camturn)[0]<3,'09 four moving shots and key screen projections')
ok(min(floor)[0]>.002 and min(deck)[0]>.61 and min(p[0]for p in seps)>1 and min(p[1] for p in seps)>.345 and max(turns)[0]<53 and max(steps)[0]<.24,'10 head, stop disc, sole and platform clearance and continuous motion')
ok(max(abs(x)for x in train[:404])<.0001 and train[540]>16 and train[638]>46 and train[-1]>55 and all(x<=y+.00001 for x,y in zip(train,train[1:])),'11 four-car train leaves after door closure')
ok(board[520]<.01 and min(board[558:683])>.99 and board[-1]<.01 and air[-1]-air[0]<-75,'12 next train display and moving aircraft')
if argv==['images']:
    images=sorted((root/'04_render').glob('SH*/*.png'))
    ok(len(images)==720 and all(p.relative_to(root).as_posix()=='04_render/SH%02d/%04d.png'%((i-1)//180+1,i) and p.open('rb').read(26)==b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'+struct.pack('>IIBB',1280,720,16,2)for i,p in enumerate(images,1)),'13 720 numbered RGB16 PNG frames')
s.frame_set(1)
print('VERIFIED CIRRUS')
