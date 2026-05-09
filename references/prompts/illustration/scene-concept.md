# 电影感概念大场景

## 参数

```json
{
  "scene": "{argument name='场景描述' example='悬浮在云端的巨型图书馆，光束从穹顶洒落'}",
  "mood": "{argument name='氛围' default='史诗感' options=['史诗感','神秘','宁静','末日','梦幻']}",
  "palette": "{argument name='色调' default='暖金色+深蓝暗部' options=['暖金色+深蓝暗部','冷蓝+紫罗兰','日落橙+暗黑剪影','青绿+柔光']}",
  "scale": "{argument name='尺度感' default='宏大' options=['宏大','亲切','微缩','无边']}",
  "detail_level": "{argument name='细节程度' default='丰富' options=['丰富','极简','电影级']}"
}
```

## 渲染 Prompt

```
电影级概念场景。{scene}。氛围{mood}，色调{palette}。

画面尺度{ scale }，{detail_level}细节。有强烈的光影对比和景深。
类似于电影关键帧的质感，16:9 宽银幕比例。数字艺术风格。
```

## 尺寸

`2752x1536` (16:9) 或 `3072x1376` (21:9 超宽)
