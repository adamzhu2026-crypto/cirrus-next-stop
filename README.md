# 下一班在云上 · CIRRUS

WindpostCanvas 为 BA-026/270 制作的单件动画试作。乘客 RIN 发现列车要关门，握着票从后面几节车厢一路追向第一节。站务机器人滑到前方，伸出红色禁行牌。乘客顶住标牌，放慢脚步，再一次试着向前。车门关闭，列车从头顶的轨道下开走，机器人放下禁行牌，投出下一班的提示。远处的楼群和穿过云层的小艇交代车站的高度。

在 07_output/CIRRUS.mp4 看全片。时长 30 秒，分辨率 1280 × 720，24 帧每秒，画面叙事，无声。第 1、181、361、541 帧切换机位。每镜持续 180 帧，逐帧文件使用全片帧号。08_preview 内每个镜头有首中尾联系表、中帧原图和 7.5 秒的小样。

## 打开和修改

1. 用 Blender 4.5.18 LTS 打开 01_project/CIRRUS.blend。可保持禁用脚本自动执行。主场景使用米制，单位比例 1。切换到相机视图，按空格播放时间轴。材质使用 Shader to RGB 节点，查看完整明暗色块请选择 EEVEE 渲染预览。
2. 在 01 CHAR 选择乘客 RIG_RIN。人物用 15 根骨骼分段绑定，可在姿态模式调整躯干、四肢、手掌和头部。TICKET 是左手里的票，服装、背包、帽檐、马尾和面部有独立物件。
3. 02 PROP 中的 BOT_RAIL 是机器人轮座，BOT_MAST 是可升降的躯干，BOT_FACE 为活动头部。BOT_SIGN 是禁行牌，PALM_HERE 是贴掌参考点。BOT_ELBOW 与 PISTON 控制可伸缩的前臂部件。NEXT_BOARD 显示下一班提示。机器人用父子关系和原生物体关键帧制作。第 296 至 455 帧，乘客右掌贴住禁行牌。若修改这段动作，请同步检查牌面、掌心和伸缩杆，工程不依赖运行时 IK。
4. 03 SET 和 04 SET 包含高架月台、护栏、站牌、吊轨和城市远景。05 MOTION 包含列车 CARAVAN、第一节的 GATE_L 和 GATE_R、其他车厢的滑门、空中小艇 SKIFF_A 和 SKIFF_B。门从第 205 帧开始合拢，到第 298 帧合上，第 404 帧后发车。修改车门时请一并检查开口与护栏的位置。
5. 07 SHOTS 有四台相机，位移、旋转和焦距均可修改。切点由时间轴标记绑定，无另行剪辑的转场。F12 渲染当前帧。选第 90、270、450、630 帧时可与相应的 match 图对照。渲染设置为 EEVEE 8 采样、Standard、RGB 16 位 PNG。默认保存路径为 //../04_render/SH01/####。若从界面批量渲染，请按 shotlist.csv 中的每段起止帧切换到对应 SHxx 目录。

## 校验及重建

在项目根目录执行。只测源工程时省去最后的 -- images。执行时读取已保存的动画与分镜，退出后不保存改动。

```
blender -b --factory-startup --disable-autoexec 01_project/CIRRUS.blend --python-exit-code 13 --python 01_project/verify.py -- images
```

完整包应有 13 项 PASS 和 VERIFIED CIRRUS。复核乘客动作、160 个掌心接触点、门距与列车启停、四组运镜、关键动作投影、站台范围、下一班显示和空中小艇。空间检查采用指定节点，无法替代对服装、头发和遮挡的逐镜观察。将 images 分别改为 test-short、test-format、test-cut、test-grip、test-door、test-train 和 test-board，可在内存中模拟截短时间轴、降为 8 位、删除切镜、移动手掌以及取消左门、车体和提示牌动画。第 01、02、04、06、07、11 和 12 项应分别检出，退出码 13。

要在副本按分镜重渲和重新编码，可用以下命令。重渲会覆盖原帧，重编码会覆盖成片和预览。第二步另需 Python 3 及含 libx264 的 FFmpeg 7.1。打开源文件和单帧渲染无需这两项。

```
blender -b --factory-startup --disable-autoexec 01_project/CIRRUS.blend --python-exit-code 13 --python 01_project/render.py -- 1 720
python 05_edit/encode.py ffmpeg
```

原包摘要见 SHA256SUMS.txt，执行记录见 CHECKS.txt。硬件、显卡驱动和软件版本不同，边缘采样等处可能略有差别。RIGHTS.md、CONTRACT-INDEX.md 与 manifest.json 分别列出创作来源及授权、附件对照和文件明细。
