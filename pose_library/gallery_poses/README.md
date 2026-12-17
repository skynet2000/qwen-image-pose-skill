# 在线姿势参考库（POSE & CHARACTER Atlas）

本目录把 [POSE & CHARACTER Atlas](https://ai-pose-gallery.anhao.app/) 的姿势目录同步进本包，作为
**姿势参考图库**使用；它和 `local_user_poses/` 的 VNCCS 骨骼 JSON 是两套东西：

| | 本目录 `gallery_poses/` | `local_user_poses/` |
| --- | --- | --- |
| 内容 | 1,439 张白模姿势参考图（288 组多角度）+ 可选深度图 | 55 个 VNCCS 骨骼旋转 JSON + 预览 |
| 用途 | 查姿势、看多角度、给接受参考图的模型当姿势/构图参考 | 在工作台生成 3D 姿势参考图 |
| 进入 ComfyUI | 否（按需下载到本地缓存） | 是（安装时拷入 `PoseLibrary/local_user_poses/`） |
| 体积 | 每张约 0.5 MB；全部约 740 MB，按需下载 | 约 2 MB |

**目录内容**

- `catalog.json` — 上游 `data/pose-zh.json` 的同步副本：1,439 条，含体系、分类、姿势编号、姿势名称、视角、图片相对路径。
- `images/` — 下载的白模原图（`.png`，不提交到 git）。
- `depth/` — 下载的深度图（`.webp`，不提交到 git）。
- `manifest.json` — 已下载条目的记录（来源、URL、本地路径，不提交到 git）。

## 用法

```bash
# 统计：288 组 / 1,439 张 / 各体系与视角数量 / 本地已下载多少
python3 scripts/gallery_poses.py stats

# 搜索：按体系、分类、视角、关键词
python3 scripts/gallery_poses.py list --family 全身单人・性感系 --angle 正面 --limit 12
python3 scripts/gallery_poses.py list --query 跪 --json

# 下载单张 / 一整组（5 个视角）/ 某个体系的正面图
python3 scripts/gallery_poses.py fetch --id full_sexy_P001_front
python3 scripts/gallery_poses.py fetch --group full_sexy_P001 --depth
python3 scripts/gallery_poses.py fetch --family 全身单人・标准系 --angle 正面 --limit 20

# 重新同步目录（上游图库更新后）
python3 scripts/gallery_poses.py sync
```

`--angle` 接受中文视角或缩写：`front`=正面、`diag`=斜侧、`side`=侧面、`high`=俯视、`low`=仰视。
`--dest` 可改缓存目录，`--base-url` 可换镜像站，`--dry-run` 只估算不下载。

## 在 Qwen-Image 3.0 Pro 中使用

```bash
python3 qpose.py generate transfer --char references/src_standing.png --gallery-pose upper80v2_P001_front --out outputs/heart.png --dry-run
```

离线检查只核对图库 ID 和本地人物图。去掉 `--dry-run` 后将按需下载姿势原图并发送两张图到百炼，可能计费。默认提示词让模型仅参考图 1 的姿势，保留图 2 的人物与服装。也可用[工作台](../../studio/README.md)截图替换图库原图。

## 其他 10 个参考库

同一套姿势之外，PoseWear 的服装 / 人像 / 场景 / 光影 / 道具 / 家具等 10 个库已经接入
`reference_library/`，用 `python3 scripts/reference_library.py collections` 查看，用法见
`reference_library/README.md`。姿势与深度仍复用本目录的缓存。

## 来源与授权

- 图库：<https://ai-pose-gallery.anhao.app/> · 源码/数据：<https://github.com/anhao/ai-pose-gallery-zh>
- 原始姿势图作者：ギア（[@giaaibusi](https://x.com/giaaibusi)，<https://ai-pose-gallery.pages.dev/>）；中文整理：Anhao（[@anhao_ai](https://x.com/anhao_ai)）
- 图片版权归原作者，**仅限个人学习与非商业创作参考**，不得打包倒卖；本包 Apache-2.0 不覆盖这些图片。
- `catalog.json` 是上游元数据的同步副本，版权与授权同上；`sync` 只更新目录，不下载图片。
