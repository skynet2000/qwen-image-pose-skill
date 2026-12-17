# 安装 Qwen Image Pose Skill

本版使用[百炼 Qwen-Image 3.0 Pro 同步接口](https://help.aliyun.com/zh/model-studio/qwen-image-generation-and-editing-api-reference)，已适配北京地域。离线推理、LoRA 和 VNCCS 节点见[本地 2.1 安装指南](local.md)。

## 安装与离线检查

使用 Python 3.10 或更新版本。以下命令适用于 macOS 和 Linux。

```bash
git clone https://github.com/skynet2000/qwen-image-pose-skill.git
cd qwen-image-pose-skill
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install Pillow
python3 qpose.py generate t2i --prompt '蓝色折纸鹤' --out outputs/crane.png --dry-run
```

作为 Agent 技能使用时，让宿主读取根目录的 [SKILL.md](../SKILL.md)，并在同一 Python 环境下执行命令。

## 配置云端

进入[百炼控制台](https://bailian.console.aliyun.com/)，选择华北 2（北京），取得业务空间 ID 及同地域 API Key。下面用隐藏输入读取密钥，避免把明文写入命令历史。

```bash
export DASHSCOPE_WORKSPACE_ID='替换为北京业务空间ID'
DASHSCOPE_API_KEY="$(python3 -c 'import getpass; print(getpass.getpass("API Key: "))')"
export DASHSCOPE_API_KEY
python3 qpose.py doctor --json
```

`doctor` 只检查依赖和变量格式。账号权限、余额和地域匹配需以实际接口响应为准。不要把密钥放入仓库、工作台状态或提示词。工作台提供仓库内的静态文件，请只绑定默认回环地址。

## 使用与排错

- [快速开始](../README.md)里的生成示例默认带 `--dry-run`。去掉该参数会向百炼发送提示词和选定的图片，可能产生费用。成功后会替换同名输出文件。
- `--input` 接受 1–3 个本地路径，按传入顺序编号。单张不超过 10 MB，单边不超过 8000 像素，长短边之比不超过 10。支持 JPEG、PNG、WebP、BMP、GIF 和 TIFF。
- `--size` 默认为 `auto`，也可用 `1024x1536`。总像素在 512² 到 2048² 之间，长短边之比不超过 8。随机种子范围为 0–2147483647，默认 424242。
- 遇到 401 或 403，先核对地域、业务空间、密钥和模型授权。遇到 429，检查限流和配额。超时后先查控制台调用记录，避免重复付费。
- 本地命令 `qpose local` 继续使用上游脚本，相对路径以仓库根目录为准。云端命令 `qpose generate` 的路径相对于执行目录。

## 离线回归

```bash
python3 -m pip install PyYAML
python3 scripts/validate_package.py
python3 -m unittest discover -s tests -v
```
