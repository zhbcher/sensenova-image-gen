# 电商直播带货界面

## 参数

```json
{
  "host_description": "{argument name='主播描述' example='年轻女性，长发，穿粉色连衣裙'}",
  "product_name": "{argument name='商品名称'}",
  "product_price": "{argument name='价格' optional example='¥299'}",
  "comments": "{argument name='评论区内容' example='[\"已下单，期待！\",\"这个颜色好看\",\"主播讲解很详细\"]'}",
  "style": "{argument name='风格' default='真实直播感' options=['真实直播感','可爱风','高端精致']}"
}
```

## 渲染 Prompt

```
电商直播带货界面截图样机。{style}。

画面布局：
- 左侧：{host_description}正在直播，手拿产品演示
- 右下角：聊天评论区滚动，包含评论：
{comments.map(c => `  · ${c}`).join('\n')}
- 左下角：商品卡片「{product_name}」{product_price ? `，价格${product_price}` : ''}
- 底部：点赞/分享/购物车图标

整体像真实手机直播截图的质感。9:16 竖版比例。
```

## 尺寸

`1536x2752` (9:16)
