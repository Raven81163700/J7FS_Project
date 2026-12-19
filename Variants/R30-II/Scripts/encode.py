"""Encode the camera reel from the 432 Cycles renders cached as high-quality JPEG."""
from pathlib import Path
import bpy,sys,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
from film import cuts,C,D,fps
assert bpy.app.background
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
n=sum(x[1] for x in cuts);files=[C/'Film'/('%04d.jpg'%j) for j in range(n)]
assert all(f.is_file() for f in files)
r=s.render;r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100;r.fps=fps
s.frame_start=1;s.frame_end=n;s.view_settings.view_transform='Standard';s.view_settings.look='None'
s.sequencer_colorspace_settings.name='sRGB'
strip=s.sequence_editor_create().strips.new_image('139 • R30',str(files[0]),channel=1,frame_start=1)
for p in files[1:]:strip.elements.append(p.name)
strip.frame_final_duration=n
r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.audio_codec='NONE'
r.ffmpeg.constant_rate_factor='PERC_LOSSLESS';r.ffmpeg.ffmpeg_preset='GOOD';r.ffmpeg.gopsize=fps
r.filepath=str(D/'Renders'/'J7FS_R30.mp4')
bpy.ops.render.render(animation=True)
