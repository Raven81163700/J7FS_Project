"""Rebake the flight camera, wingman, strike, raiders and carriers on the V6 scene.
Run in Blender after editing the associated motion curves. Save to commit new keys.
"""
import bpy,sys,os
from pathlib import Path
base=Path(__file__).resolve().parent;lib=base
sys.path.insert(0,str(lib))
import stage,patrol,incursion as inc,zenith as z
from flight import *
s=bpy.context.scene
cam=s.camera
def move(o,fn,frames,scale=False):
 o.animation_data_clear()
 stage.animate(o,fn,frames,scale)
 stage.linear(o)
def edit():
 move(cam,lambda t:lens(t)[0],range(1,1755))
 cam.data.animation_data_clear()
 for f in range(1,1755):
  cam.data.lens=lens((f-1)/24)[1];cam.data.keyframe_insert('lens',frame=f)
 stage.linear(cam.data)
 s.timeline_markers.clear()
 for t,label in cuts:s.timeline_markers.new(label,frame=round(1+t*24))
 s['cut_frames']=[round(1+t*24) for t,_ in cuts]
 for ob in (cam,cam.data):
  for fc in ob.animation_data.action.fcurves:
   for k in fc.keyframe_points:
    if int(k.co.x) in [round(a*24) for a,b in cuts]:k.interpolation='CONSTANT'
 move(s.objects['J8F | Cover'],patrol.pose,range(529,1755,2))
 rig=s.objects['Camera ship | J8F']
 move(rig,patrol.mount,range(529,1755))
 if 'set' in rig:del rig['set']
 for k,key in enumerate(['Fuselage','Starboard','Fin']):
  o=s.objects['High 00 | '+key]
  move(o,lambda t:z.shed(0,t,k-1) if k else z.pose(0,t),range(1045,1755))
 move(s.objects['High 25 | Fuselage'],lambda t:z.pose(25,t),range(1045,1757,3))
 for i in range(len(inc.hulls)):
  o=s.objects['Crown %02d'%i]
  move(o,lambda t:inc.ship(i,t),range(1045,1769,12),True)
 for i in range(len(inc.raids)):
  o=s.objects.get('Raptor %02d'%i)
  if o is None:
   src=s.objects['Raptor 08']
   o=src.copy();o.name='Raptor %02d'%i;src.users_collection[0].objects.link(o);o.hide_set(True)
  move(o,lambda t:inc.pose(i,t),range(1045,1757,2),True)

 import duel
 duel.bake()

if __name__=='__main__':
 frame=s.frame_current
 edit()
 s.frame_set(frame)
