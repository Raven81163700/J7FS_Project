# 歼-7FS 139 号 · R30 翼根双炮改型 v2.0

本目录为独立静态美术工程。在仓库根目录运行 git lfs pull 后打开下表中的模型。建模使用 Blender 4.3.2，另用 4.5.18 LTS 验证和出图。模型不依赖网络、其他飞机项目或外置贴图。


**本版改动**　根据歼-7II 图集的机侧和机腹照片重画外形，去掉第一版的凸起银色圆头及装饰环，改用窄口缘、浅色长罩和深色贴体护板。本目录仅收录第二版改型及原机备份。

## 使用入口

| 文件 | 内容 |
|---|---|
| [整机](Modeling/J7FS_139_R30.blend) | 已改型的完整飞机。打开后在 J7FS 集合下展开 R30 的左右子集合。相机和原工作室保留在 Studio 预览集合。 |
| [机炮组件库](Modeling/R30_Components.blend) | 8 个独立外观网格。通过文件 → 追加 → Collection → R30 组导入，保持原机坐标。组件库不含改形的机身与原格栅，完整接合效果以整机为准。 |
| [备选吊舱](Modeling/C1_Study.blend) | 单独评审的 C1 外观模型，无挂架、无飞机。 |
| [整机 GLB](Exports/J7FS_139_R30.glb) · [组件 GLB](Exports/R30_Components.glb) · [吊舱 GLB](Exports/C1_Study.glb) | 均内嵌贴图，可直接导入其他工具。整机约 138 万三角面。 |
| [原机备份](Original/J7FS.blend) | 仓库静态母版的逐字节副本。要恢复原机，请直接打开备份。隐藏新增集合仍会保留已变形蒙皮和精简后的格栅。 |
| [设计说明](Documentation/Design.md) | 三方向评审、架空参数、事实边界与资料链接。 |

## 版本和检查

- 基线为 [J7FS_Project / main](https://github.com/Raven81163700/J7FS_Project/tree/c1198e60122409782e4d3b6dceb31a1bd8c90a8b)，提交 c1198e60122409782e4d3b6dceb31a1bd8c90a8b。建模前与交付前均核对了远端 HEAD。本版位于独立的 Variants/R30-II 目录，渲染成图和视频随本地交付包保存。
- 原机 Persistent/Deliverables/J7FS.blend 的 SHA-256 为 8df9aef96808aeadb1883ee5172489c4c5799f63914de6ddd751fa54f42473fa。V6 动画版保留在原仓库，未复制到本包或修改。
- 原机 198 个飞机对象中的 195 个通过网格、变换、父级和材质槽对比。变化仅涉及压力壳与两件原有下整流罩。两件重命名后的格栅仍归原组，另加 8 件机炮外观网格，合计 206 个飞机对象。
- 30 张打包图像的哈希与原机一致。对比了材质节点输入、压力壳 UV 和拓扑。检查新增组件的左右镜像、退化面及与邻近非改型零件的三角面相交。贴合机身的搭接面与组件内部接缝不列为外部碰撞。详见 Documentation 下的 Changes.json、Audit_3.json、Audit_5.json。
- 三个 GLB 均经 Khronos glTF Validator 校验，错误及警告均为零。信息级提示按文件计数，见 Documentation/glTF.json。

## 重建

以下命令从本目录运行，使用安装在本机的 Blender 可执行程序。先复制整个目录再重建，脚本会覆盖相应的派生工程和出图。建模与导出建议 4.3.2，影片编码脚本使用 4.5 的 VSE 接口。

~~~powershell
blender -b --python-exit-code 1 -P Scripts/build.py
blender -b --python-exit-code 1 -P Scripts/pod.py
blender -b --python-exit-code 1 -P Scripts/exchange.py
blender -b --python-exit-code 1 -P Scripts/audit.py
blender -b Modeling/J7FS_139_R30.blend --python-exit-code 1 -P Scripts/studio.py -- Overall Below Port Mouth Forward Fairing Pair Starboard Profile
blender -b Modeling/J7FS_139_R30.blend --python-exit-code 1 -P Scripts/film.py
blender -b --python-exit-code 1 -P Scripts/encode.py
~~~

Scripts/mesh.py 提供公用曲面工具和原图集 UV 映射。film.py 会跳过缓存中同名的逐帧 JPEG。修改模型后请为 R30_CACHE 指定新的空目录，并让 film.py、encode.py 使用同一路径。默认缓存目录为 ReviewCache。

复查原版对照图时，用 Original/J7FS.blend 运行 studio.py 的 Port 机位，先把所得 Port.png 改名为 Original.png，再渲染改型。C1_Study.blend 已设好展示相机。校验 GLB 时可将本地 gltf-validator 包的入口文件路径作为 node Scripts/validate.cjs 的第一个参数。

