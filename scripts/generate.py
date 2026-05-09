#!/usr/bin/env python3
"""SenseNova 图像生成 — 调用 SenseNova U1 Fast 模型生成图像。

使用标准的 OpenAI Images API 格式。

用法:
    python3 generate.py --prompt "一只猫" --size 2048x2048
    python3 generate.py --prompt-file output/prompts/my-prompt.md --size 2752x1536
    python3 generate.py --prompt "太空场景" --task-slug space-scene --size 1536x2752

API Key 配置 (优先级):
    1. --api-key 命令行参数
    2. SENSENOVA_API_KEY 环境变量
    3. 从 ~/.openclaw/openclaw.json 读取 sensenova provider 的 apiKey

输出:
    - 图片保存到 output/images/<task-slug>-<timestamp>.png
    - Prompt 自动保存到 output/prompts/<task-slug>-<timestamp>.md
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Optional
from urllib.request import urlretrieve

from openai import OpenAI

# ── 默认配置 ──────────────────────────────────────────────
DEFAULT_MODEL = "sensenova-u1-fast"
DEFAULT_SIZE = "2752x1536"
DEFAULT_BASE_URL = "https://token.sensenova.cn/v1"

VALID_SIZES = {
    "1664x2496", "2496x1664",  # 2:3 / 3:2
    "1760x2368", "2368x1760",  # 3:4 / 4:3
    "1824x2272", "2272x1824",  # 4:5 / 5:4
    "2048x2048",               # 1:1
    "2752x1536", "1536x2752",  # 16:9 / 9:16
    "3072x1376",               # 21:9
    "1344x3136",               # 9:21
}

# ── 输出路径 ──────────────────────────────────────────────
SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
DEFAULT_PROMPT_DIR = SKILL_ROOT / "output" / "prompts"
DEFAULT_IMAGE_DIR = SKILL_ROOT / "output" / "images"


def _timestamp() -> str:
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def _slugify(text: str) -> str:
    """生成文件名友好的短名称."""
    import re
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    return text[:40]


def load_api_key_from_config() -> Optional[str]:
    """从 OpenClaw 配置文件读取 SenseNova API Key."""
    config_path = Path.home() / ".openclaw" / "openclaw.json"
    if not config_path.exists():
        return None
    try:
        text = config_path.read_text()
        try:
            import json5
            config = json5.loads(text)
        except ImportError:
            config = json.loads(_strip_jsonc(text))
        providers = config.get("models", {}).get("providers", {})
        sensenova = providers.get("sensenova", {})
        return sensenova.get("apiKey")
    except Exception:
        return None


def _strip_jsonc(text: str) -> str:
    import re
    text = re.sub(r'//.*$', '', text, flags=re.MULTILINE)
    text = re.sub(r'/\*.*?\*/', '', text, flags=re.DOTALL)
    text = re.sub(r',(\s*[}\]])', r'\1', text)
    return text


def resolve_api_key(cli_key: Optional[str]) -> str:
    if cli_key:
        return cli_key
    env_key = os.environ.get("SENSENOVA_API_KEY")
    if env_key:
        return env_key
    config_key = load_api_key_from_config()
    if config_key:
        return config_key
    print("❌ 未找到 SenseNova API Key。请通过以下方式之一配置：", file=sys.stderr)
    print("   1. export SENSENOVA_API_KEY=sk-xxx", file=sys.stderr)
    print("   2. 在 openclaw.json 的 models.providers.sensenova 中配置 apiKey", file=sys.stderr)
    print("   3. 使用 --api-key 参数", file=sys.stderr)
    sys.exit(1)


def resolve_base_url(cli_url: Optional[str]) -> str:
    if cli_url:
        return cli_url.rstrip("/")
    env_url = os.environ.get("SENSENOVA_BASE_URL")
    if env_url:
        return env_url.rstrip("/")
    return DEFAULT_BASE_URL


def save_prompt(prompt: str, task_slug: str) -> Path:
    """保存 prompt 到 output/prompts/ 并返回路径."""
    DEFAULT_PROMPT_DIR.mkdir(parents=True, exist_ok=True)
    ts = _timestamp()
    path = DEFAULT_PROMPT_DIR / f"{task_slug}-{ts}.md"
    path.write_text(f"# Prompt — {task_slug}\n\nGenerated: {ts}\n\n---\n\n{prompt}\n", encoding="utf-8")
    print(f"📝 Prompt 已保存: {path}")
    return path


def generate_image(
    prompt: str,
    *,
    api_key: str,
    base_url: str,
    model: str = DEFAULT_MODEL,
    size: str = DEFAULT_SIZE,
    n: int = 1,
) -> list[str]:
    """调用 SenseNova 图像生成 API，返回图片 URL 列表."""
    client = OpenAI(base_url=base_url, api_key=api_key)

    print(f"🎨 SenseNova 图像生成")
    print(f"   Base URL: {base_url}")
    print(f"   Model:    {model}")
    print(f"   Size:     {size}")
    print(f"   N:        {n}")
    print(f"   Prompt:   {prompt[:120]}{'...' if len(prompt) > 120 else ''}")
    print()

    try:
        resp = client.images.generate(
            model=model,
            prompt=prompt,
            size=size,
            n=n,
        )
    except Exception as e:
        print(f"❌ API 调用失败: {e}", file=sys.stderr)
        sys.exit(1)

    urls = [d.url for d in resp.data if d.url]
    if not urls:
        print("⚠️ API 返回了空结果", file=sys.stderr)
        sys.exit(1)

    print(f"✅ 获取到 {len(urls)} 张图片")
    return urls


def resolve_output_path(task_slug: str, index: int = 0, total: int = 1) -> Path:
    """根据命名规则生成输出图片路径."""
    DEFAULT_IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    ts = _timestamp()
    if total == 1:
        return DEFAULT_IMAGE_DIR / f"{task_slug}-{ts}.png"
    else:
        return DEFAULT_IMAGE_DIR / f"{task_slug}-{ts}_{index + 1}.png"


def download_images(urls: list[str], task_slug: str, output_path_override: Optional[str] = None) -> list[str]:
    """下载图片到本地，返回保存路径列表."""
    saved = []
    n = len(urls)

    for i, url in enumerate(urls):
        if output_path_override:
            path = Path(output_path_override) if n == 1 else \
                Path(output_path_override).parent / f"{Path(output_path_override).stem}_{i + 1}{Path(output_path_override).suffix}"
        else:
            path = resolve_output_path(task_slug, i, n)

        path.parent.mkdir(parents=True, exist_ok=True)
        urlretrieve(url, str(path))

        file_size = path.stat().st_size
        print(f"✅ 第 {i + 1} 张已保存: {path} ({file_size:,} bytes)")
        saved.append(str(path))

    return saved


def main():
    parser = argparse.ArgumentParser(
        description="SenseNova 图像生成 (OpenAI Images API)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--prompt", default=None, help="图像生成提示词（与 --prompt-file 二选一）")
    parser.add_argument("--prompt-file", default=None, help="从文件读取 prompt")
    parser.add_argument("--output", default=None, help="输出图片路径（覆盖默认命名规则）")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="模型 ID")
    parser.add_argument("--size", default=DEFAULT_SIZE,
                        help="图像尺寸，支持: " + " ".join(sorted(VALID_SIZES)))
    parser.add_argument("--n", type=int, default=1, help="生成数量")
    parser.add_argument("--task-slug", default=None, help="任务短名称（用于文件命名）")
    parser.add_argument("--api-key", default=None, help="API Key (优先级最高)")
    parser.add_argument("--base-url", default=None, help="API Base URL")

    args = parser.parse_args()

    # 解析 prompt
    if args.prompt_file:
        prompt_path = Path(args.prompt_file)
        if not prompt_path.exists():
            print(f"❌ Prompt 文件不存在: {prompt_path}", file=sys.stderr)
            sys.exit(1)
        prompt = prompt_path.read_text(encoding="utf-8").strip()
        # 跳过可能的 frontmatter
        if prompt.startswith("# "):
            lines = prompt.split("\n")
            # 找到 --- 分隔符后的内容
            for idx, line in enumerate(lines):
                if line.strip() == "---" and idx > 0:
                    prompt = "\n".join(lines[idx + 1:]).strip()
                    break
    elif args.prompt:
        prompt = args.prompt
    else:
        print("❌ 需要 --prompt 或 --prompt-file", file=sys.stderr)
        sys.exit(1)

    if args.size not in VALID_SIZES:
        print(f"❌ 不支持的尺寸: {args.size}", file=sys.stderr)
        print(f"   支持以下尺寸: {', '.join(sorted(VALID_SIZES))}", file=sys.stderr)
        sys.exit(1)

    # 生成 task slug
    task_slug = args.task_slug or _slugify(prompt[:50])

    # 保存 prompt
    if not args.prompt_file:
        save_prompt(prompt, task_slug)

    api_key = resolve_api_key(args.api_key)
    base_url = resolve_base_url(args.base_url)

    start = time.time()
    urls = generate_image(
        prompt=prompt,
        api_key=api_key,
        base_url=base_url,
        model=args.model,
        size=args.size,
        n=args.n,
    )
    elapsed = time.time() - start

    saved = download_images(urls, task_slug, args.output)
    print(f"\n⏱️  耗时 {elapsed:.1f}s，共生成 {len(saved)} 张图片")

    print(f"\nOUTPUT_FILES:")
    for p in saved:
        print(p)


if __name__ == "__main__":
    main()
