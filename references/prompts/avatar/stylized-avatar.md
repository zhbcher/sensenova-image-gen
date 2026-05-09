# 风格化头像

## 参数

```json
{
  "character": "{argument name='角色描述' example='年轻女性，短发，戴圆框眼镜'}",
  "style": "{argument name='风格' default='卡通' options=['卡通','像素风','赛博朋克','水彩','扁平矢量','日系动漫','3D渲染']}",
  "expression": "{argument name='表情' default='微笑' options=['微笑','酷','温暖','自信','神秘']}",
  "background": "{argument name='背景' default='纯色渐变' options=['纯色渐变','透明/白色','场景背景','抽象几何']}",
  "palette": "{argument name='配色偏好' optional default='根据风格自动选择'}"
}
```

## 渲染 Prompt

```
个人头像。{character}。{style}风格。表情{expression}。

背景是{background}。{palette ? `配色：${palette}。` : ''}

方形构图 1:1，头像居中，构图饱满。画质清晰细腻。
```

## 尺寸

`2048x2048` (1:1)
