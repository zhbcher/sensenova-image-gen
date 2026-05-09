# 高密度信息图

## 参数

```json
{
  "topic": "{argument name='主题'}",
  "layout": "{argument name='布局' default='上中下三栏' options=['上中下三栏','左中右三栏','四宫格','中心辐射']}",
  "modules": "{argument name='模块列表' example='[{\"title\":\"核心数据\",\"items\":[\"用户增长 240%\",\"日活 120万\"]},{\"title\":\"三大优势\",\"items\":[\"高性能\",\"低成本\",\"易扩展\"]}]'}",
  "style": "{argument name='视觉风格' default='现代商务' options=['现代商务','扁平插画','科技蓝','暖色调']}",
  "palette": "{argument name='配色' default='蓝白为主+橙色点缀'}"
}
```

## 渲染 Prompt

```
信息图布局：{layout}。主题：{topic}。{style}视觉风格，{palette}。

画面分为以下模块：
{modules.map((m, i) => `${i + 1}. ${m.title}：${m.items.join('、')}`).join('\n')}

每个模块用卡片分隔，配小图标。数据用大号数字突出。
整体清晰易读，信息层次分明。16:9 比例。
```

## 尺寸

`2752x1536` (16:9)
