# 歼-7FS 静态三维模型工程（J7FS）

歼-7FS 静态三维美术复原模型（编号 139，白／红涂装），Blender 4.3.2 LTS 制作。
本仓库只收录工程、模型、贴图与建模脚本等资产，不包含渲染成图和渲染过程产物。

## 原版与架空改型

- [原版静态母版](Persistent/Deliverables/J7FS.blend) 保留在原路径，未改装机炮。改型前的整库快照见 [original-before-r30](https://github.com/Raven81163700/J7FS_Project/tree/original-before-r30)。
- [R30 双炮改型 v2](Variants/R30-II/README.md) 是单独的静态美术版本，包含[整机 Blender 工程](Variants/R30-II/Modeling/J7FS_139_R30.blend)、[整机 GLB](Variants/R30-II/Exports/J7FS_139_R30.glb)、组件和重建脚本。原版 V6 动画工程保持不变。

## 目录

| 路径 | 内容 |
|---|---|
| `Persistent/Deliverables/J7FS.blend` | Blender 主工程，贴图已内嵌，可直接打开查看、修改和重新出图 |
| `Persistent/Deliverables/J7FS.glb` | glTF 二进制完整模型，贴图内嵌 |
| `Persistent/Deliverables/J7FS.fbx` | FBX 模型，贴图内嵌 |
| `Persistent/Deliverables/J7FS.mtl` | OBJ 的材质库文件 |
| `Persistent/Deliverables/J7FS_OBJ.zip` | OBJ + MTL 压缩包（`J7FS.obj`、`J7FS.mtl`） |
| `Persistent/Deliverables/Textures/` | 完整 PBR 贴图集，29 张 PNG：底色、法线、粗糙度 |
| `work/*.py`、`work/register.json` | 建模、材质、导出与检查脚本 |
| `work/models/*.blend` | 17 个阶段模型快照，记录建模迭代过程 |
| `work/textures/` | 脚本直接使用的贴图源文件（与交付贴图一致） |
| `work/references/` | 建模参考图 73 张（仅图片，检索网页缓存未收录） |

模型相关数据（来自项目日志）：导出时 198 个对象、76 个材质、29 张位图；`J7FS.blend` 内嵌 30 张位图。

## 获取仓库与 Git LFS

原版静态工程的三个大文件使用 Git LFS 管理：

- `Persistent/Deliverables/J7FS.blend`
- `Persistent/Deliverables/J7FS.glb`
- `Persistent/Deliverables/J7FS.fbx`

改型的整机 Blender 文件和 GLB 也使用 Git LFS。改型目录中的 Original 引用与原版母版相同的 LFS 对象。

克隆前请先安装 Git LFS：

```powershell
git lfs install
git clone https://github.com/Raven81163700/J7FS_Project.git
```

如果克隆后大文件只是几十字节的指针文本，请确认已安装 Git LFS 后执行 `git lfs pull`。

## 使用说明

- **Blender**：直接打开 `Persistent/Deliverables/J7FS.blend`。默认渲染输出路径指向作者本机，重新出图前请在输出设置中改为自己的路径。
- **GLB / FBX**：导入任意支持对应格式的 DCC、引擎或查看器即可，贴图已内嵌。
- **OBJ**：`J7FS.obj` 单文件约 104.6 MiB，超过 GitHub 单文件 100 MiB 上限，因此与 MTL 一起打包为 `J7FS_OBJ.zip`（24.05 MiB）。使用时解压到 `Persistent/Deliverables/` 目录，使 `J7FS.obj`、`J7FS.mtl` 与 `Textures/` 位于同一级目录，MTL 中的 `Textures/…` 相对路径即可正常解析。
- **脚本**：保留原始 `work/` 目录结构，脚本按原工程的相对路径查找 `models/`、`textures/`、`../Persistent/Deliverables/` 等目录。部分脚本依赖 Blender 4.3.2、OptiX GPU 或 Windows 路径；缺少的 `qa/`、`logs/` 等目录由脚本运行时生成，未纳入仓库。
- **校验**：`SHA256SUMS.txt` 记录仓库中全部 210 个文件的 SHA-256（不含清单自身）。可在 Git Bash 中运行 `sha256sum -c SHA256SUMS.txt`，或使用 PowerShell 的 `Get-FileHash` 逐项核对。

## 未上传的内容

按要求未上传渲染成果和中间过程日志，包括：

- `work/qa/`：全部质量检查渲染图与测试导出（约 1.1 GB）
- `Persistent/Deliverables/J7FS_Preview.png`：最终渲染预览图（5120 × 2816）
- `work/logs/`：构建、检查与导出日志（约 57 MB）
- `outputs/`：与 `Persistent/` 完全重复的交付副本
- `work/__pycache__/`、`work/optix7cache.db`：Python 与 OptiX 缓存
- `work/references/` 中的 HTML/JSON 检索缓存

这些文件仍保留在作者本地工作目录中，需要时可用 `work/` 下的脚本重新生成。