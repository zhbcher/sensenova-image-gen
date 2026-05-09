# 活动/峰会/发布会海报

## 参数

```json
{
  "event_name": "{argument name='活动名称'}",
  "event_type": "{argument name='活动类型' options=['技术峰会','产品发布会','音乐节','展览','论坛','年会']}",
  "date": "{argument name='日期'}",
  "speakers": "{argument name='主讲嘉宾' optional}",
  "style": "{argument name='视觉风格' default='科技感' options=['科技感','高端商务','艺术设计感','年轻潮流']}",
  "palette": "{argument name='配色' default='深色背景+霓虹色点缀'}"
}
```

## 渲染 Prompt

```
{event_type}宣传海报。{style}视觉风格。{palette}。

活动名称"{event_name}"最醒目位置。
日期：{date}。
{speakers ? `主讲嘉宾：${speakers}。` : ''}

画面有{event_type}的元素氛围——{event_type === '技术峰会' ? '代码/芯片/网络抽象图案' : event_type === '产品发布会' ? '产品轮廓光晕/舞台光束' : event_type === '音乐节' ? '音符/舞台/人群剪影' : '抽象几何装饰'}。

16:9 横幅，专业排版，信息层次清晰。
```

## 尺寸

`2752x1536` (16:9)
