#!/usr/bin/env python3
"""SenseNova 图像生成 — 调用 SenseNova U1 Fast 模型生成图像。

使用标准的 OpenAI Images API 格式。支持多 API Key 池随机负载均衡。

用法:
    python3 generate.py --prompt "一只猫" --size 2048x2048
    python3 generate.py --prompt-file output/prompts/my-prompt.md --size 2752x1536
    python3 generate.py --prompt "太空场景" --task-slug space-scene --size 1536x2752

API Key 配置 (优先级):
    1. --api-key 命令行参数 (多个key用逗号分隔)
    2. SENSENOVA_API_KEYS 环境变量 (逗号分隔，多key负载均衡)
    3. SENSENOVA_API_KEY 环境变量 (单key，向后兼容)
    4. 技能根目录下的 api_keys.txt 文件 (每行一个key)
    5. 从 ~/.openclaw/openclaw.json 读取 sensenova provider 的 apiKey

多 Key 策略:
    - 每次调用随机选择一个可用 Key
    - 如果调用失败（429限流/401鉴权），自动尝试下一个 Key
    - 最多重试所有 Key 一轮

输出:
    - 图片保存到 output/images/<task-slug>-<timestamp>.png
    - Prompt 自动保存到 output/prompts/<task-slug>-<timestamp>.md
"""

import argparse
import json
import os
import random
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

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

# ── Key 池来源 ───────────────────────────────────────────
DEFAULT_KEYS_FILE = SKILL_ROOT / "api_keys.txt"  # 每行一个key


def _timestamp() -> str:
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def _slugify(text: str) -> str:
    """生成文件名友好的短名称."""
    import re
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    return text[:40]


def _mask_key(key: str) -> str:
    """脱敏显示 Key，只保留前后各4个字符."""
    if len(key) <= 8:
        return key[:4] + "****"
    return key[:4] + "****" + key[-4:]


# ── 多 Key 池管理 ───────────────────────────────────────

def load_api_keys_from_file(filepath: Path) -> list[str]:
    """从文件加载 Key 池（每行一个，跳过空行和注释行）."""
    if not filepath.exists():
        return []
    keys = []
    for line in filepath.read_text(encoding="utf-8").strip().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        keys.append(line)
    return keys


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


def _is_valid_api_key(key: str) -> bool:
    """校验 Key 格式：跳过空值、模板占位符、明显无效的值."""
    if not key or not key.strip():
        return False
    k = key.strip()
    # 跳过环境变量模板占位符 ${...}
    if k.startswith("${") and k.endswith("}"):
        return False
    # 必须是 sk- 开头
    if not k.startswith("sk-"):
        return False
    # 最小长度 sk- + 至少 20 字符
    if len(k) < 24:
        return False
    return True


def resolve_api_keys(cli_key: Optional[str]) -> list[str]:
    """解析所有可用的 API Key，返回去重后的 Key 列表。

    优先级:
    1. --api-key 参数 (逗号分隔)
    2. SENSENOVA_API_KEYS 环境变量 (逗号分隔)
    3. SENSENOVA_API_KEY 环境变量 (单key)
    4. 技能目录下的 api_keys.txt 文件
    5. openclaw.json sensenova provider 的 apiKey
    """
    keys: list[str] = []

    def _add_key(k: str) -> None:
        if _is_valid_api_key(k) and k not in keys:
            keys.append(k)

    # 1. CLI 参数
    if cli_key:
        for k in cli_key.split(","):
            _add_key(k)
        if keys:
            print(f"🔑 使用 CLI 传入的 {len(keys)} 个 Key")
            return keys

    # 2. SENSENOVA_API_KEYS (逗号分隔)
    env_keys = os.environ.get("SENSENOVA_API_KEYS", "")
    if env_keys:
        for k in env_keys.split(","):
            _add_key(k)

    # 3. SENSENOVA_API_KEY (单key，向后兼容)
    env_key = os.environ.get("SENSENOVA_API_KEY", "")
    if env_key:
        _add_key(env_key)

    # 4. api_keys.txt 文件
    file_keys = load_api_keys_from_file(DEFAULT_KEYS_FILE)
    for k in file_keys:
        _add_key(k)

    # 5. openclaw.json (过滤掉模板占位符)
    config_key = load_api_key_from_config()
    if config_key:
        _add_key(config_key)

    return keys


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


def is_retryable_error(error: Exception) -> bool:
    """判断错误是否可以换 Key 重试."""
    msg = str(error).lower()
    # 429 限流 / 401 鉴权过期 / 403 额度不足 / 5xx 服务端错误
    retryable = (
        "429" in msg or "rate" in msg or
        "401" in msg or "unauthorized" in msg or
        "403" in msg or "forbidden" in msg or "quota" in msg or
        "500" in msg or "502" in msg or "503" in msg or
        "timeout" in msg or "connection" in msg
    )
    return retryable


def generate_image_with_keys(
    prompt: str,
    *,
    api_keys: list[str],
    base_url: str,
    model: str = DEFAULT_MODEL,
    size: str = DEFAULT_SIZE,
    n: int = 1,
) -> tuple[list[str], str]:
    """使用 Key 池调用 API，自动重试。

    返回 (urls, used_key)。
    """
    if not api_keys:
        print("❌ 没有可用的 API Key", file=sys.stderr)
        sys.exit(1)

    # 随机打乱 Key 顺序，实现负载均衡
    shuffled = list(api_keys)
    random.shuffle(shuffled)

    last_error = None
    for attempt, key in enumerate(shuffled, 1):
        masked = _mask_key(key)
        try:
            client = OpenAI(base_url=base_url, api_key=key)

            if attempt == 1 or len(shuffled) > 1:
                print(f"🎨 SenseNova 图像生成 (Key {attempt}/{len(shuffled)}: {masked})")
                print(f"   Base URL: {base_url}")
                print(f"   Model:    {model}")
                print(f"   Size:     {size}")
                print(f"   N:        {n}")
                print(f"   Prompt:   {prompt[:120]}{'...' if len(prompt) > 120 else ''}")
                print()

            resp = client.images.generate(
                model=model,
                prompt=prompt,
                size=size,
                n=n,
            )

            urls = [d.url for d in resp.data if d.url]
            if not urls:
                print(f"⚠️ Key {masked} 返回了空结果，尝试下一个...", file=sys.stderr)
                last_error = Exception("API 返回空结果")
                continue

            print(f"✅ 获取到 {len(urls)} 张图片 (使用 Key: {masked})")
            return urls, key

        except Exception as e:
            last_error = e
            if is_retryable_error(e) and attempt < len(shuffled):
                print(f"⚠️ Key {masked} 失败 ({e})，切换下一个 Key...", file=sys.stderr)
                time.sleep(0.5)  # 短暂延迟避免连续冲击
                continue
            else:
                print(f"❌ Key {masked} 调用失败: {e}", file=sys.stderr)
                if attempt == len(shuffled):
                    print(f"\n❌ 所有 {len(shuffled)} 个 Key 均已尝试失败", file=sys.stderr)
                    sys.exit(1)
                continue

    # 理论上不会到这里
    print(f"\n❌ 所有 {len(shuffled)} 个 Key 均失败: {last_error}", file=sys.stderr)
    sys.exit(1)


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
        from urllib.request import urlretrieve
        urlretrieve(url, str(path))

        file_size = path.stat().st_size
        print(f"✅ 第 {i + 1} 张已保存: {path} ({file_size:,} bytes)")
        saved.append(str(path))

    return saved


def main():
    parser = argparse.ArgumentParser(
        description="SenseNova 图像生成 (OpenAI Images API) — 支持多 Key 负载均衡",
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
    parser.add_argument("--api-key", default=None,
                        help="API Key，多个用逗号分隔 (优先级最高)")
    parser.add_argument("--base-url", default=None, help="API Base URL")

    args = parser.parse_args()

    # 解析 prompt
    if args.prompt_file:
        prompt_path = Path(args.prompt_file)
        if not prompt_path.exists():
            print(f"❌ Prompt 文件不存在: {prompt_path}", file=sys.stderr)
            sys.exit(1)
        prompt = prompt_path.read_text(encoding="utf-8").strip()
        if prompt.startswith("# "):
            lines = prompt.split("\n")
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

    task_slug = args.task_slug or _slugify(prompt[:50])

    # 保存 prompt
    if not args.prompt_file:
        save_prompt(prompt, task_slug)

    # ── 解析 Key 池 ──────────────────────────────────────
    api_keys = resolve_api_keys(args.api_key)
    base_url = resolve_base_url(args.base_url)

    if len(api_keys) > 1:
        print(f"🔑 Key 池: {len(api_keys)} 个 Key 可用，将随机选择 + 失败自动切换")
    elif len(api_keys) == 0:
        print("❌ 未找到 SenseNova API Key。请通过以下方式之一配置：", file=sys.stderr)
        print("   1. export SENSENOVA_API_KEYS=sk-xxx,sk-yyy (推荐，多Key负载均衡)", file=sys.stderr)
        print("   2. export SENSENOVA_API_KEY=sk-xxx (单Key)", file=sys.stderr)
        print(f"   3. 在 {DEFAULT_KEYS_FILE} 中每行放一个 Key", file=sys.stderr)
        print("   4. 在 openclaw.json 的 models.providers.sensenova 中配置 apiKey", file=sys.stderr)
        print("   5. 使用 --api-key 参数 (多个用逗号分隔)", file=sys.stderr)
        sys.exit(1)

    start = time.time()
    urls, _used_key = generate_image_with_keys(
        prompt=prompt,
        api_keys=api_keys,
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
