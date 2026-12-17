# 姿势 3D 查看器

零构建的 3D 姿势浏览器：左侧点姿势，右侧 3D 人偶实时摆出，可旋转 / 缩放 / 平移，
用来检查关节、机位和身体朝向，再决定用哪个姿势出图。

## 运行

在仓库根目录：

```bash
python3 qpose.py serve --port 8787
```

打开 <http://localhost:8787/studio/pose3d/>。

如果选图台已经在跑，直接点右上角的「3D 姿势查看器」即可。

## 功能

- 55 个本仓库自带的 VNCCS 姿势（`pose_library/local_user_poses/`）
- 浏览器本地解压 MakeHuman 网格 + 形变，不需要 ComfyUI 或后端
- 左键旋转、滚轮缩放、右键平移；切换姿势时保持当前视角
- 姿势列表带预览图，支持关键词搜索

## 技术说明

- 3D 引擎复用 VNCCS PoseStudio 的 `PoseViewerCore`（MIT，© 2025 MiuProject），
  位于 `pose_studio/core.js`
- MakeHuman 网格 / 形变 / 蒙皮资产为 CC0 1.0，位于 `pose_studio/assets/`
- 姿势 JSON 用 50 根骨骼的欧拉角描述，`viewer.setPose()` 直接应用
- 首次加载约 37 MB 网格资产，之后浏览器缓存

## 在 Qwen-Image 3.0 Pro 中使用截图

点击「生成姿势参考图」保存当前视角。打开 `studio/pose3d/state.json`，把 `poseImage` 的值传给 `python3 qpose.py generate transfer` 的 `--pose-ref`，人物图用 `--char`。切换姿势会清空旧截图的关联。点击「复制给 agent」可复制选择信息。

工作台只保存本地状态。请先用 `--dry-run` 校验，再按[安装说明](../install/setup.md)配置云端调用。
