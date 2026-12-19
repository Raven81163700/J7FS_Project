"""Connect sRGB albedo and linear ORM/normal atlases. The final project stores all images internally."""
import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage,patrol
def material(m,src):
 nodes=m.node_tree.nodes;link=m.node_tree.links.new
 bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
 bs.name='Principled BSDF'
 def image(key,y):
  im=bpy.data.images.load(str((src/(m.name+'_'+key+'.png')).resolve()))
  if key!='BaseColor':im.colorspace_settings.name='Non-Color'
  im.pack();im.filepath='//J8F/'+im.name
  n=nodes.new('ShaderNodeTexImage');n.location=(-800,y);n.image=im;n.label=key
  return n.outputs[0]
 link(image('BaseColor',350),bs.inputs['Base Color'])
 split=nodes.new('ShaderNodeSeparateColor');split.location=(-410,0);link(image('ORM',0),split.inputs[0])
 link(split.outputs[1],bs.inputs['Roughness']);link(split.outputs[2],bs.inputs['Metallic'])
 normal=nodes.new('ShaderNodeNormalMap');normal.location=(-390,-340);normal.inputs['Strength'].default_value=.77
 link(image('Normal',-350),normal.inputs['Color']);link(normal.outputs[0],bs.inputs['Normal'])
 if m.name=='J8F_Glass':bs.inputs['Alpha'].default_value=.34
