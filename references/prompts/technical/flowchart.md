# 流程图/决策图

## 参数

```json
{
  "process_name": "{argument name='流程名称'}",
  "steps": "{argument name='步骤' example='[\"用户登录\",\"验证身份\",\"查询数据库\",\"返回结果(fail)\",\"返回结果(success)\",\"加载首页\"]'}",
  "decision_points": "{argument name='决策节点索引' example='[3]' description='哪些步骤有 Yes/No 分支，从0开始计数'}",
  "style": "{argument name='风格' default='暗色技术风' options=['暗色技术风','浅色专业','彩色']}",
  "layout": "{argument name='走向' default='自上而下' options=['自上而下','左至右']}"
}
```

## 渲染 Prompt

```
流程图：{process_name}。{style}风格，{layout}走向。

步骤：
{steps.map((s, i) => {
  const isDecision = decision_points.includes(i);
  return isDecision ? `${i + 1}. <判断> ${s} → Yes/No 分叉` : `${i + 1}. ${s}`;
}).join('\n')}

用标准流程图形状：开始/结束用圆角矩形、处理步骤用矩形、判断用菱形。
箭头标明方向。所有文字清晰可读。16:9 比例。
```

## 尺寸

`2752x1536` (16:9)
