# 139 号 · V6

使用 Blender 4.3.2（Windows x64）。安装 Git LFS 后在仓库根目录运行以下命令，再打开 V6/J7FS_139_V6.blend。模型、歼-8F 贴图与音轨已打包。系列创作参见 [镜头与风格提示词](139_Series_Prompts.md)。

```powershell
git lfs pull --include="Animation/V6/*.blend"
```

原生 F12 预览使用的环境视频未入库。需要预览时，在 Animation/V6 目录运行以下命令重建，需 FFmpeg 在 PATH 中。最终 GPU 渲染可直接使用最后一条命令，首尾帧均包含在内。

```powershell
$bl = 'C:\Program Files\Blender Foundation\Blender 4.3\blender.exe'
& $bl -b J7FS_139_V6.blend --python-exit-code 1 -P FlightRender/render139.py -- outputs/plate 1 1752 1920 PLATE
ffmpeg -framerate 24 -start_number 1 -i outputs/plate/139_%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p FlightRender/Airfield_Atmosphere.mp4
& $bl -b J7FS_139_V6.blend --python-exit-code 1 -P FlightRender/render139.py -- outputs/film 1 1752 1920 FINAL
```
