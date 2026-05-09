# SenseNova 图像生成 API 参考

## 基本信息

SenseNova U1 Fast 遵循标准 **OpenAI Images API** 格式。

| 项目 | 值 |
|------|-----|
| **Base URL** | `https://token.sensenova.cn/v1` |
| **API 协议** | OpenAI Images API (`POST /v1/images/generations`) |
| **认证方式** | `Bearer <api_key>` |
| **SDK** | `from openai import OpenAI` |

## 图像生成

### Endpoint

```
POST /v1/images/generations
```

### 请求参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `model` | string | 是 | — | 固定为 `sensenova-u1-fast` |
| `prompt` | string | 是 | — | 图像描述文本，最大 4096 token |
| `size` | string | 否 | `2752x1536` | 图像尺寸，见下方支持列表 |
| `n` | integer | 否 | `1` | 生成图片数量 |

### 支持尺寸（11 种）

| 尺寸 | 比例 |
|------|------|
| `1664x2496` | 2:3 |
| `2496x1664` | 3:2 |
| `1760x2368` | 3:4 |
| `2368x1760` | 4:3 |
| `1824x2272` | 4:5 |
| `2272x1824` | 5:4 |
| `2048x2048` | 1:1 |
| `2752x1536` | 16:9 |
| `1536x2752` | 9:16 |
| `3072x1376` | 21:9 |
| `1344x3136` | 9:21 |

### 响应格式

```json
{
  "created": 1713167890,
  "data": [
    { "url": "https://cdn.sensenova.dev/gen/..." }
  ]
}
```

- `url`: 生成的图片临时下载链接
- `created`: Unix 时间戳

### 请求示例 (Python)

```python
from openai import OpenAI

client = OpenAI(
    base_url="https://token.sensenova.cn/v1",
    api_key="your-api-key",
)

resp = client.images.generate(
    model="sensenova-u1-fast",
    prompt="一只在太空站里喝咖啡的橘猫，数字艺术风格",
    size="2752x1536",
    n=1,
)

print(resp.data[0].url)
```

### 请求示例 (curl)

```bash
curl https://token.sensenova.cn/v1/images/generations \
  -H "Authorization: Bearer $SENSENOVA_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "sensenova-u1-fast",
    "prompt": "一只可爱的橘猫",
    "size": "2048x2048",
    "n": 1
  }'
```

## Prompt 编写建议

SenseNova U1 Fast 支持丰富的 prompt 描述（最大 4096 token），可以：

1. **详细描述布局**: 明确左右、上下的排版结构
2. **指定颜色方案**: 如"柔和的粉色、淡黄色和浅蓝色为主色调"
3. **定义视觉风格**: 如"可爱卡通风格""数字艺术风格""写实照片风格"
4. **列出具体内容**: 直接写出需要出现在图中的所有文字和元素
5. **使用结构化描述**: 分区块、分条目地描述每个区域的内容
