# 移动 App 界面样机

## 参数

```json
{
  "app_name": "{argument name='App 名称' default='MyApp'}",
  "screen_type": "{argument name='界面类型' options=['首页Feed','个人主页','设置页','聊天界面','Dashboard','商品详情页']}",
  "style": "{argument name='设计风格' default='现代简约' options=['现代简约','暗色模式','渐变彩色','极简白','新拟态']}",
  "content_elements": "{argument name='界面元素' example='顶部搜索框、分类标签栏、3张内容卡片、底部导航栏(首页/发现/消息/我的)'}",
  "accent_color": "{argument name='主题色' default='蓝色'}"
}
```

## 渲染 Prompt

```
移动应用 UI 界面样机。{style}设计风格，{accent_color}为主题色。

这是{app_name}的{screen_type}界面。界面包含以下元素：
{content_elements}

所有文字都是模拟内容，使用占位文本。界面完整、真实感强。
展示在手机屏幕框架内，9:16 竖版比例。
```

## 尺寸

`1536x2752` (9:16)
