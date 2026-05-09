# 方法总览/Pipeline 图（学术用）

## 参数

```json
{
  "method_name": "{argument name='方法名称'}",
  "stages": "{argument name='处理阶段' example='[\"输入图像\",\"特征提取(ResNet)\",\"注意力模块\",\"特征融合\",\"输出分割图\"]'}",
  "data_flow": "{argument name='数据流' default='左→右' options=['左→右','上→下']}",
  "style": "{argument name='风格' default='学术白底' options=['学术白底','暗色工程风']}",
  "highlight_stage": "{argument name='高亮阶段索引' optional description='用不同颜色突出哪个阶段是创新点，从0开始'}"
}
```

## 渲染 Prompt

```
学术方法总览 Pipeline 图。{method_name}。{style}风格。{data_flow}数据流向。

处理阶段：
{stages.map((s, i) => {
  const isHighlight = highlight_stage === i;
  return `${i + 1}. ${isHighlight ? '【核心创新】' : ''}${s}`;
}).join('\n')}

各阶段用箭头连接，每阶段用矩形框。{highlight_stage !== undefined ? `第${highlight_stage + 1}阶段用不同颜色高亮表示本文创新点。` : ''}
白色背景，深蓝/灰蓝配色。等宽或学术字体。图下方保留图注位置。
```

## 尺寸

`2752x1536` (16:9)
