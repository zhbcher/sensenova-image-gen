# A vs B 对比信息图

## 参数

```json
{
  "topic": "{argument name='对比主题'}",
  "side_a": "{argument name='A方名称' default='方案A'}",
  "side_b": "{argument name='B方名称' default='方案B'}",
  "a_points": "{argument name='A方要点' example='[\"成本低\",\"部署快\"]'}",
  "b_points": "{argument name='B方要点' example='[\"功能全\",\"扩展强\"]'}",
  "winner": "{argument name='推荐方' optional options=['A','B','看场景']}",
  "style": "{argument name='风格' default='现代商务'}"
}
```

## 渲染 Prompt

```
对比信息图：{topic}。{style}风格。

左半部分（{side_a}）：列出以下优点：{a_points.join('、')}
右半部分（{side_b}）：列出以下优点：{b_points.join('、')}

中间用明显的分隔线。{winner ? `底部标注"推荐：${winner}"。` : '底部标注"选择取决于具体场景"。'}

配色：{side_a}用蓝色系，{side_b}用橙色系，中间分隔用灰色。
16:9 横幅比例，信息清晰可对比。
```

## 尺寸

`2752x1536` (16:9) 或 `2048x2048` (1:1 方形版)
