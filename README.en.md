# Qwen Image Pose Skill

[![Checks](https://github.com/skynet2000/qwen-image-pose-skill/actions/workflows/validate.yml/badge.svg)](https://github.com/skynet2000/qwen-image-pose-skill/actions/workflows/validate.yml) · [中文](README.md) · [Agent skill](SKILL.md) · [Changelog](CHANGELOG.md)

Generate images, edit a photo or transfer a pose with **local ComfyUI and Qwen-Image 2.1**. This adaptation of [Arekejoker's project](https://github.com/Arekejoker/qwen21-nsfw-pose-skill) uses [ChatR Labs Omni INT8 ConvRot](https://huggingface.co/chatrlabs/Qwen-Image-2.1-Uncensored-Omni-Quantized). No hosted inference or API keys are required.

## Local quick start

Install Python 3.10+ and ComfyUI. Follow the [download and checksum guide](install/setup.md) for the transformer, text encoder and VAE (17.28 GB total). Start ComfyUI on `http://127.0.0.1:8188` and run from the project root. Both `generate` and its v2.0 alias `local` use ComfyUI.

```bash
python3 qpose.py doctor
python3 qpose.py generate t2i --name gym --prompt "Red boxing gloves by a gym window at dawn" --out outputs/gym.png
python3 qpose.py generate edit --name edit --input references/src_standing.png --prompt "Change only the background to a sunny gym" --out outputs/edit.png
python3 qpose.py serve --port 8787
```

## Pick references

<img src="pose_library/local_user_poses/Uncategorized/Boxing Stance.webp" width="170" alt="Bundled Boxing Stance preview" />

Open the [3D studio](http://127.0.0.1:8787/studio/pose3d/) and capture the Boxing Stance shown above. Install the VNCCS pose LoRA and run the following command from a second terminal. For other poses use the `poseImage` path in `studio/pose3d/state.json`.

```bash
python3 qpose.py generate transfer --char references/src_standing.png --pose-ref outputs/workbench/pose-Uncategorized-Boxing-Stance.png --out outputs/boxing.png
```

Local inputs and the 55 bundled poses work offline after installation. External thumbnails in the [picker](http://127.0.0.1:8787/reference_library/web/), gallery downloads and catalog updates need a network connection. The [upstream examples (adult content)](LOCAL.en.md) use the original 2.1 weights. Results can differ with Omni.

Code is licensed under [Apache-2.0](LICENSE). Separate terms apply to [atlas images](pose_library/gallery_poses/README.md), [character references](reference_library/README.md) and [studio assets](studio/README.md). See [upstream credits](LOCAL.en.md#acknowledgements).
