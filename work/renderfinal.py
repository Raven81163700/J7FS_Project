import bpy,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import studio,exchange
f=exchange.final_dir/'J7FS.blend'
bpy.ops.wm.open_mainfile(filepath=str(f))
sc=bpy.context.scene
studio.gpu(sc)
print('Final',sc.render.filepath,sc.render.resolution_x,sc.render.resolution_y,sc.camera.data.lens,sc.cycles.samples,flush=True)
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE' and i.users)
assert Path(bpy.path.abspath(sc.render.filepath)).resolve()==f.with_name('J7FS_Preview.png')
bpy.ops.render.render(write_still=True)
