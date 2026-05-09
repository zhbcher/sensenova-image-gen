#!/usr/bin/env python3
"""检测 SenseNova 图像生成技能的运行模式。

Mode A: SENSENOVA_API_KEY 已配置 → 可以直接出图
Mode C: 无 API Key → 退化为 prompt 顾问

用法:
    python3 check-mode.py
    python3 check-mode.py --json
"""

import json
import os
import sys
from pathlib import Path


def find_api_key() -> bool:
    """检查是否有可用的 API Key."""
    # 1. 环境变量
    if os.environ.get("SENSENOVA_API_KEY"):
        return True

    # 2. OpenClaw 配置
    config_path = Path.home() / ".openclaw" / "openclaw.json"
    if config_path.exists():
        try:
            text = config_path.read_text()
            try:
                import json5
                config = json5.loads(text)
            except ImportError:
                import re
                text = re.sub(r'//.*$', '', text, flags=re.MULTILINE)
                text = re.sub(r'/\*.*?\*/', '', text, flags=re.DOTALL)
                text = re.sub(r',(\s*[}\]])', r'\1', text)
                config = json.loads(text)
            providers = config.get("models", {}).get("providers", {})
            sensenova = providers.get("sensenova", {})
            if sensenova.get("apiKey"):
                return True
        except Exception:
            pass

    return False


def main():
    has_key = find_api_key()
    mode = "A" if has_key else "C"

    if "--json" in sys.argv:
        result = {
            "mode": mode,
            "has_api_key": has_key,
            "recommendation": "直接调用 generate.py 出图" if has_key else "先帮用户写 prompt，保存到 output/prompts/",
        }
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(f"Mode: {mode}")
        if has_key:
            print("✅ API Key 已配置 → 可以本地直接出图")
            print("   使用 scripts/generate.py 生成图片")
            print("   图片保存到 output/images/")
        else:
            print("⚠️ 未检测到 API Key → 退化为 Prompt 顾问模式")
            print("   帮用户写好 prompt，保存到 output/prompts/")
            print("   配置 SENSENOVA_API_KEY 后可以切换到 Mode A")


if __name__ == "__main__":
    main()
