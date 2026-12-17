# Qwen Image Pose Skill

[![项目检查](https://github.com/skynet2000/qwen-image-pose-skill/actions/workflows/validate.yml/badge.svg)](https://github.com/skynet2000/qwen-image-pose-skill/actions/workflows/validate.yml) · [English](README.en.md) · [安装](install/setup.md) · [Agent 技能](SKILL.md) · [更新记录](CHANGELOG.md)

在本机 **ComfyUI + Qwen-Image 2.1** 上文生图、编辑图片或迁移姿势。默认使用你安装在本地的 [ChatR Labs Omni INT8 ConvRot](https://huggingface.co/chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized)。无需 API Key，生成失败时不会切换到云端。

本项目改编自 [Arekejoker 的姿势工具](https://github.com/Arekejoker/qwen21-nsfw-pose-skill)。从 v2.0.0 升级后，`generate` 和 `doctor` 都使用本机 ComfyUI，旧命令 `local` 和 `doctor --local` 仍可用。

## 本地运行

1. 安装 Python 3.10+ 和 ComfyUI。按[安装指南](install/setup.md)下载扩散模型、文本编码器和 VAE，共约 17.28 GB。姿势迁移还需要 VNCCS 姿势 LoRA。
2. 启动 ComfyUI，默认地址为 `http://127.0.0.1:8188`。在仓库根目录运行自检，确认三个文件都能被识别。
3. 执行需要的命令。图片和运行参数会保存到 `outputs/`。

```bash
python3 qpose.py doctor
python3 qpose.py generate t2i --name gym --prompt "清晨的拳击馆，窗边一双红色拳套，柔和侧光" --out outputs/gym.png
python3 qpose.py generate edit --name edit --input references/src_standing.png --prompt "把背景换成明亮的训练室，保留人物和衣着" --out outputs/edit.png
```

## 用参考图控制姿势

<img src="pose_library/local_user_poses/Uncategorized/Boxing Stance.webp" width="170" alt="内置拳击姿势预览" />

上图为内置的拳击姿势预览。启动工作台，选择 Boxing Stance，调整视角，点击「生成姿势参考图」。

```bash
python3 qpose.py pose show "Boxing Stance" --json
python3 qpose.py serve --port 8787
```

在另一个终端进入仓库根目录。下面的命令将姿势截图作为图 1，人物作为图 2。换姿势时，请使用 `studio/pose3d/state.json` 中 `poseImage` 的实际路径。

```bash
python3 qpose.py generate transfer --char references/src_standing.png --pose-ref outputs/workbench/pose-Uncategorized-Boxing-Stance.png --out outputs/boxing.png
```

- [3D 工作台](http://127.0.0.1:8787/studio/pose3d/)内置 55 个姿势。调整视角后点击「生成姿势参考图」，把 `studio/pose3d/state.json` 的 `poseImage` 路径传给 `--pose-ref`。
- [选图台](http://127.0.0.1:8787/reference_library/web/)提供 12 个素材库，含 288 组、1,439 张姿势参考图。缩略图来自外部站点。正式执行 `--gallery-pose` 时会按需下载原图。
- 两个页面只负责预览、选择和复制命令。运行 `python3 qpose.py capabilities --json` 查看所有入口。

## 模型与许可

使用已下载的模型、本地图片和内置姿势可以离线推理。选图台的远程缩略图、图库下载和目录更新需要联网。模型权重单独下载，许可见[模型卡](https://huggingface.co/chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized)。Omni 合并了额外的适配器，[上游案例与实测数据（含成人示例）](LOCAL.md)使用的是原始 2.1 权重。

代码沿用 [Apache-2.0](LICENSE)，保留原作者署名。第三方素材适用各自的授权，详见[姿势图库](pose_library/gallery_poses/README.md)、[参考库](reference_library/README.md)、[工作台](studio/README.md)和[上游致谢](LOCAL.md#致谢)。
