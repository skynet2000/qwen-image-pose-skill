# Qwen Image Pose Skill

[![项目检查](https://github.com/skynet2000/qwen-image-pose-skill/actions/workflows/validate.yml/badge.svg)](https://github.com/skynet2000/qwen-image-pose-skill/actions/workflows/validate.yml) · [English](README.en.md) · [安装](install/setup.md) · [Agent 技能](SKILL.md) · [更新记录](CHANGELOG.md)

用 **Qwen-Image 3.0 Pro** 生成图片、编辑最多三张参考图，或把指定姿势迁移到人物照片。可用命令行直接操作，也可以先在本地工作台选择姿势、人物、服装和场景。

> 本版改编自 [Arekejoker 的 2.1 项目](https://github.com/Arekejoker/qwen21-nsfw-pose-skill)。从 v1 升级时请注意，`generate` 现在走阿里云百炼北京地域，会上传提示词和输入图片，可能产生费用。**原有 ComfyUI 命令请把 `generate` 改成 `local`**，自检改用 `doctor --local`。本地模式保留原脚本、LoRA 和工作流，详见[本地指南（含成人示例）](LOCAL.md)。

## 先离线试跑

在仓库根目录使用 Python 3.10+。以下命令只校验参数、输入文件及图库 ID，不上传、不下载、不生成文件。

```bash
python3 -m pip install Pillow
python3 qpose.py generate t2i --prompt "清晨的拳击馆，窗边一双红色拳套，柔和侧光" --size 1536x1024 --out outputs/gym.png --dry-run
python3 qpose.py generate edit --input references/src_standing.png --prompt "把背景换成明亮的训练室，保留人物和衣着" --out outputs/edit.png --dry-run
python3 qpose.py generate transfer --char references/src_standing.png --pose-ref "pose_library/local_user_poses/Uncategorized/Boxing Stance.webp" --out outputs/boxing.png --dry-run
```

按[安装指南](install/setup.md)设置 `DASHSCOPE_WORKSPACE_ID` 与 `DASHSCOPE_API_KEY`。运行 `python3 qpose.py doctor --json` 检查配置。确认有权上传图片并接受费用后，去掉 `--dry-run` 执行。输出为一张 PNG。

## 用参考图控制姿势

<img src="pose_library/local_user_poses/Uncategorized/Boxing Stance.webp" width="170" alt="内置拳击姿势预览" />

上图是自带的拳击姿势预览。`transfer` 会把姿势放在图 1，人物放在图 2，默认保留图 2 的脸、发型、衣着和背景。自定义 `--prompt` 会替换整段指令，请明确每张图的用途。需要第三张服装或场景参考时，用 `edit --input 人物.png 服装.png 场景.png` 并按该顺序写提示词。

```bash
python3 qpose.py pose show "Boxing Stance" --json
python3 qpose.py gallery list --query 比心 --limit 5
python3 qpose.py generate transfer --char references/src_standing.png --gallery-pose upper80v2_P001_front --out outputs/heart.png --dry-run
python3 qpose.py ref collections
python3 qpose.py serve --port 8787
```

- [3D 工作台](http://127.0.0.1:8787/studio/pose3d/)内置 55 个姿势。调整视角后点击「生成姿势参考图」，把 `studio/pose3d/state.json` 的 `poseImage` 路径传给 `--pose-ref`。
- [选图台](http://127.0.0.1:8787/reference_library/web/)提供 12 个素材库，含 288 组、1,439 张姿势参考图。缩略图来自外部站点。正式执行 `--gallery-pose` 时会按需下载原图。
- 两个页面只负责预览、选择和复制命令。运行 `python3 qpose.py capabilities --json` 查看所有入口。

## 模型与许可

[百炼 API](https://help.aliyun.com/zh/model-studio/qwen-image-generation-and-editing-api-reference) 使用 `qwen-image-3.0-pro`。本地 2.1 的采样器、LoRA、工作流 JSON 和历史样图仅适用于本地模式。云端模型遵循平台的内容限制。

代码沿用 [Apache-2.0](LICENSE)，保留原作者署名。第三方素材适用各自的授权，详见[姿势图库](pose_library/gallery_poses/README.md)、[参考库](reference_library/README.md)、[工作台](studio/README.md)和[上游致谢](LOCAL.md#致谢)。
