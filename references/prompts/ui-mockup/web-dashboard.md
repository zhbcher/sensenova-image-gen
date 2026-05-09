# Web 管理后台 Dashboard

## 参数

```json
{
  "dashboard_type": "{argument name='Dashboard类型' options=['数据看板','用户管理','内容管理','系统监控','电商后台']}",
  "style": "{argument name='设计风格' default='暗色模式' options=['暗色模式','浅色专业','现代蓝色','紫色暗色']}",
  "widgets": "{argument name='小组件' example='顶部4个统计卡片(用户数/收入/订单/转化率)、折线图(30天趋势)、饼图(来源分布)、底部表格'}",
  "accent_color": "{argument name='主题色' default='蓝色'}"
}
```

## 渲染 Prompt

```
Web Dashboard 管理后台界面。{style}设计风格，{accent_color}为主题色。

这是一个{dashboard_type}类型的后台界面。布局：
- 左侧深色导航栏（图标+文字菜单）
- 右侧主内容区包含：{widgets}

界面专业完整，数据使用模拟数字，图表清晰。16:9 横版比例。
所有文字为英文或模拟内容。
```

## 尺寸

`2752x1536` (16:9)
