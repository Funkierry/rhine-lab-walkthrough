"""Blender 5.3 edit assembly. 13 linked masters, two embedded 48 kHz PCM tracks."""
from pathlib import Path
import sys,bpy,numpy as np,hashlib
sys.path.insert(0,str(Path(__file__).parent))
from layout import *
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
info=json.loads((W/'schedule.json').read_text('utf8'));m=np.load(W/'motion.npz')
cuts=m['cuts'].tolist()
dst=W/'Edit.blend'
def path(i):return W/'parts'/(name(i)+'.mp4')
def pack():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.preferences.filepaths.save_version=0
 s=bpy.context.scene;s.name='光庭  /  步行参观 · 成片剪辑'
 s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
 s.render.fps=120;s.render.fps_base=1.;s.frame_start=1;s.frame_end=N;s.frame_step=1
 s.render.engine='CYCLES';s.render.use_sequencer=True;s.view_settings.view_transform='Standard'
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16';s.render.filepath='//revisions/cut_'
 e=s.sequence_editor_create();e.use_prefetch=False
 stage=T/'edit_stage.blend'
 for i,room in enumerate(info['rooms']):
  if i and i%5==0:
   bpy.ops.wm.save_as_mainfile(filepath=str(stage),compress=False,relative_remap=False)
   bpy.ops.wm.open_mainfile(filepath=str(stage),load_ui=False,use_scripts=False)
   s=bpy.context.scene;e=s.sequence_editor
   bpy.context.preferences.filepaths.save_version=0
  p=path(i);assert sha(p)==json.loads(p.with_suffix('.json').read_text('utf8'))['movie']
  strip=e.strips.new_movie(name(i)+'   '+TITLES[i],str(p),3,cuts[i]+1)
  assert strip.duration==cuts[i+1]-cuts[i] and strip.left_handle==cuts[i]+1 and strip.right_handle==cuts[i+1]+1 and strip.fps==120
  strip.color_tag='COLOR_%02d'%([5,4,4,4,3,3,3,1,1,1,6,4,4][i]);strip.select=False
  s.timeline_markers.new('%02d   %s'%(i+1 if i<12 else i+2,TITLES[i]),frame=round(room['room_start']*120)+1)
  print(i+1,strip.duration,strip.fps,flush=True)
 s.timeline_markers.new('13   电梯',frame=25521)
 for ch,(label,f) in enumerate([('音乐 · 参观配乐','Music.wav'),('环境声 · 脚步 · 门与电梯','Space.wav')],1):
  tr=e.strips.new_sound(label,str(W/f),ch,1);tr.sound.pack();tr.show_waveform=True
  assert tr.duration==N and tr.volume==1.0;tr.select=False;e.channels[ch].name=label
 e.channels[3].name='画面  4K 120 fps'
 for ar in bpy.context.screen.areas:
  if ar.type=='VIEW_3D':
   ar.type='SEQUENCE_EDITOR';sp=ar.spaces.active;sp.view_type='SEQUENCER_PREVIEW';sp.show_region_ui=False
 s.frame_set(1);s.sync_mode='AUDIO_SYNC'
 tx=bpy.data.texts.new('00   剪辑说明')
 tx.write('四分钟步行参观，13 条连续渲染分段，14 处参观标记。1–28800 帧，120 fps。第三轨链接 parts 目录下的 10 位 HEVC 画面，内含镜头畸变与调色。第一轨是配乐（未提供音乐时为空白），第二轨是脚步、空间与机械声。两轨均为独立打包的立体声 PCM。按 H 切换选中条带的静音状态。机位和门扇动画见 Promenade.blend。')
 bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=True)
 bpy.ops.file.make_paths_relative();s.render.filepath='//revisions/cut_'
 bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
def validate():
 bpy.ops.wm.open_mainfile(filepath=str(dst),load_ui=False,use_scripts=False)
 s=bpy.context.scene;e=s.sequence_editor
 assert s.frame_start==1 and s.frame_end==N and s.render.fps==120 and s.render.fps_base==1 and len(s.timeline_markers)==14
 mov=sorted([q for q in e.strips if q.type=='MOVIE'],key=lambda st:st.left_handle)
 snd=sorted([q for q in e.strips if q.type=='SOUND'],key=lambda st:st.channel)
 assert len(mov)==13 and len(snd)==2
 checked=[]
 for i,q in enumerate(mov):
  assert q.filepath.startswith('//') and Path(bpy.path.abspath(q.filepath)).resolve()==path(i)
  assert q.left_handle==cuts[i]+1 and q.right_handle==cuts[i+1]+1 and not q.mute and q.fps==120 and q.channel==3
  checked.append([q.filepath,q.left_handle,q.right_handle-1])
 for i,q in enumerate(snd):
  assert not q.mute and q.sound.packed_file and q.channel==i+1 and q.duration==N and q.volume==1.
 s.render.resolution_percentage=25;s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='8'
 tests=[1,271,14400,18071,26441,28545,28800]
 for f in tests:
  s.frame_set(f);s.render.filepath=str(W/f'check/edit_{f:05}.png');bpy.ops.render.render(write_still=True)
 jdump(W/'edit.json',dict(sha256=sha(dst),masters=checked,packed_tracks=2,markers=len(s.timeline_markers),checks=tests,frames=N))
 print('Reopened and checked edit',dst,N,flush=True)
if __name__=='__main__':
 if '--check' not in sys.argv:pack()
 validate()
