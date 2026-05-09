# 纯白底电商产品图

## 参数

```json
{
  "product": "{argument name='产品描述' example='白色无线耳机充电仓，开盖状态'}",
  "angle": "{argument name='拍摄角度' default='正面微侧' options=['正面','正面微侧','45度','俯视','多角度组合']}",
  "style": "{argument name='风格' default='电商白底' options=['电商白底','极简光影','高级影棚']}",
  "highlights": "{argument name='重点展示' optional example='耳机内部红色网罩细节、充电指示灯'}"
}
```

## 渲染 Prompt

```
{style}产品摄影。纯白色背景（255,255,255），{product}。{angle}角度拍摄。

{highlights ? `重点展示：${highlights}。` : ''}

专业产品摄影布光，柔和均匀。无阴影或轻微自然投影。构图居中。
1:1 方形构图。画面干净无杂物。
```

## 尺寸

`2048x2048` (1:1)
