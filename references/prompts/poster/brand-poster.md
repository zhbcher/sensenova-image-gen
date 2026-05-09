# 品牌主视觉海报

## 参数

```json
{
  "style": "{argument name='视觉风格' default='现代简约' options=['现代简约','科技感','国潮','极简黑白','复古','赛博朋克','自然有机']}",
  "subject": "{argument name='海报主体' options=['产品','人物','抽象图形','文字为主']}",
  "palette": "{argument name='配色' default='深蓝渐变+金色点缀'}",
  "headline": "{argument name='主标题'}",
  "subtitle": "{argument name='副标题' optional}",
  "cta": "{argument name='行动号召文字' optional default='了解更多'}",
  "mood": "{argument name='情绪' default='高端专业' options=['高端专业','年轻活力','温暖亲和','酷炫前卫']}"
}
```

## 渲染 Prompt

```
品牌主视觉海报。{style}风格。画面主体是{subject}。
配色：{palette}。整体氛围{ mood }。

主标题"{headline}"，大字居中。
{subtitle ? `副标题"${subtitle}"，在主标题下方。` : ''}
{cta ? `底部有 CTA 按钮"${cta}"。` : ''}

画面干净有留白，专业排版，16:9 横幅比例。
```

## 尺寸

`2752x1536` (16:9)
