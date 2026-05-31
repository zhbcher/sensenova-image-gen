#!/usr/bin/env python3
"""检测 SenseNova 图像生成技能的运行模式。

Mode A: 至少 1 个 API Key 可用 → 可以直接出图
Mode C: 无 API Key → 退化为 prompt 顾问

用法:
    python3 check-mode.py
    python3 check-mode.py --json
"""

import json
import os
import sys
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
DEFAULT_KEYS_FILE = SKILL_ROOT / "api_keys.txt"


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
    if k.startswith("${") and k.endswith("}"):
        return False
    if not k.startswith("sk-"):
        return False
    if len(k) < 24:
        return False
    return True


def find_api_keys() -> tuple[bool, int]:
    """检查可用的 API Key 数量和来源。(has_key, count)"""
    keys: list[str] = []

    def _add_key(k: str) -> None:
        if _is_valid_api_key(k) and k not in keys:
            keys.append(k)

    # 1. SENSENOVA_API_KEYS (逗号分隔，多key)
    env_keys = os.environ.get("SENSENOVA_API_KEYS", "")
    if env_keys:
        for k in env_keys.split(","):
            _add_key(k)

    # 2. SENSENOVA_API_KEY (单key)
    env_key = os.environ.get("SENSENOVA_API_KEY", "")
    if env_key:
        _add_key(env_key)

    # 3. api_keys.txt 文件
    if DEFAULT_KEYS_FILE.exists():
        for line in DEFAULT_KEYS_FILE.read_text(encoding="utf-8").strip().splitlines():
            _add_key(line)

    # 4. OpenClaw 配置
    config_path = Path.home() / ".openclaw" / "openclaw.json"
    if config_path.exists():
        try:
            text = config_path.read_text()
            try:
                import json5
                config = json5.loads(text)
            except ImportError:
                config = json.loads(_strip_jsonc(text))
            providers = config.get("models", {}).get("providers", {})
            sensenova = providers.get("sensenova", {})
            config_key = sensenova.get("apiKey", "")
            _add_key(config_key)
        except Exception:
            pass

    count = len(keys)
    return (count > 0, count)


def main():
    has_key, count = find_api_keys()
    mode = "A" if has_key else "C"

    if "--json" in sys.argv:
        result = {
            "mode": mode,
            "has_api_key": has_key,
            "key_count": count,
            "recommendation": f"直接调用 generate.py 出图 ({count} 个 Key)" if has_key else "先帮用户写 prompt，保存到 output/prompts/",
        }
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(f"Mode: {mode}")
        if has_key:
            print(f"✅ {count} 个 API Key 可用 → 可以本地直接出图 (多Key负载均衡)")
            print(f"   使用 scripts/generate.py 生成图片")
            print(f"   图片保存到 output/images/")
        else:
            print("⚠️ 未检测到 API Key → 退化为 Prompt 顾问模式")
            print("   帮用户写好 prompt，保存到 output/prompts/")
            print(f"   配置方式: 编辑 {DEFAULT_KEYS_FILE} 或设置 SENSENOVA_API_KEYS 环境变量")


if __name__ == "__main__":
    main()
