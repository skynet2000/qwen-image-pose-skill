# Qwen Image Pose Skill

[![Checks](https://github.com/skynet2000/qwen-image-pose-skill/actions/workflows/validate.yml/badge.svg)](https://github.com/skynet2000/qwen-image-pose-skill/actions/workflows/validate.yml) · [中文](README.md) · [Agent skill](SKILL.md) · [Changelog](CHANGELOG.md)

Generate from text, edit one to three images, or transfer a pose using [Qwen-Image 3.0 Pro](https://help.aliyun.com/zh/model-studio/qwen-image-generation-and-editing-api-reference). This version adapts [Arekejoker's project](https://github.com/Arekejoker/qwen21-nsfw-pose-skill).

**Upgrading from v1** — `generate` now sends prompts and input images to Alibaba Cloud Model Studio in Beijing. Charges and platform content limits apply. For ComfyUI 2.1, replace `generate` with `local` and use `doctor --local`. The original scripts, LoRAs, workflow graphs and historical results belong to the [local guide (adult examples)](LOCAL.en.md).

## Offline quick start

Run from the project root with Python 3.10+. Dry runs validate local files and parameters without uploading, downloading or creating output images.

```bash
python3 -m pip install Pillow
python3 qpose.py generate t2i --prompt "Red boxing gloves by a gym window at dawn" --size 1536x1024 --out outputs/gym.png --dry-run
python3 qpose.py generate edit --input references/src_standing.png --prompt "Change only the background to a sunny gym" --out outputs/edit.png --dry-run
python3 qpose.py generate transfer --char references/src_standing.png --pose-ref "pose_library/local_user_poses/Uncategorized/Boxing Stance.webp" --out outputs/boxing.png --dry-run
```

Set `DASHSCOPE_WORKSPACE_ID` and `DASHSCOPE_API_KEY` from the same Beijing workspace in your environment. Run `python3 qpose.py doctor --json` to check configuration offline. Remove `--dry-run` only when ready to upload and pay for one PNG. Existing output files are replaced on success.

## Pick references

<img src="pose_library/local_user_poses/Uncategorized/Boxing Stance.webp" width="170" alt="Bundled Boxing Stance preview" />

The preview above is a bundled reference. Pose transfer takes the pose from image 1 and preserves the person and outfit from image 2. A custom prompt replaces this instruction. Use `edit --input one.png two.png three.png` for three ordered references.

Run `python3 qpose.py serve` to open the [3D studio](http://127.0.0.1:8787/studio/pose3d/) and [reference picker](http://127.0.0.1:8787/reference_library/web/). Capture one of 55 poses and pass the `poseImage` path in `studio/pose3d/state.json` to `--pose-ref`. Alternatively use `--gallery-pose upper80v2_P001_front`. Thumbnails load from third parties. Generation with a gallery ID downloads the reference on demand.

Use `python3 qpose.py capabilities --json` for the full command list. See [installation](install/setup.md) for configuration, limits and tests.

Code is licensed under [Apache-2.0](LICENSE). Separate terms apply to [atlas images](pose_library/gallery_poses/README.md), [character references](reference_library/README.md) and [studio assets](studio/README.md). See [upstream credits](LOCAL.en.md#acknowledgements).
