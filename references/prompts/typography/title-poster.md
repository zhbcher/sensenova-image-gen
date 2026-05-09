# 大字主张型海报

## 参数

```json
{
  "headline": "{argument name='主标题大字'}",
  "style": "{argument name='排版风格' default='瑞士极简' options=['瑞士极简','日式高能量','复古印刷','霓虹灯效']}",
  "palette": "{argument name='配色' default='黑白+单色点缀' example='黑白+红色点缀 或 深蓝底+白色大字+黄色高亮'}",
  "background": "{argument name='背景' default='纯色' options=['纯色','渐变','纹理','照片背景']}"
}
```

## 渲染 Prompt

```
大字主张型海报。{style}排版风格。{palette}。

主标题"{headline}"占画面 60% 以上面积，粗体大字，视觉冲击力强。
背景{background}。没有多余装饰元素，以文字排版为主视觉。

16:9 横幅比例，干净利落，像专业平面设计作品。
```

## 尺寸

`2752x1536` (16:9) 或 `1536x2752` (9:16 竖版)
