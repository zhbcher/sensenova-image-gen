# 系统架构图

## 参数

```json
{
  "system_name": "{argument name='系统名称'}",
  "layers": "{argument name='架构层次' example='[\"CDN层\",\"负载均衡\",\"应用服务(容器化)\",\"缓存(Redis)\",\"数据库(PostgreSQL)\",\"消息队列(Kafka)\",\"对象存储(S3)\"]'}",
  "style": "{argument name='视觉风格' default='暗色技术风' options=['暗色技术风','浅色工程图','AWS架构图风']}",
  "arrows": "{argument name='数据流向' default='单向自上而下' options=['单向自上而下','双向','多向']}",
  "icons": "{argument name='图标风格' default='简洁几何' options=['简洁几何','AWS风格图标','纯文字标签']}"
}
```

## 渲染 Prompt

```
系统架构图。{system_name}。{style}。

架构层次（{arrows}数据流）：
{layers.map((l, i) => `${i + 1}. ${l}`).join('\n')}

每层用矩形框表示，层之间用箭头连接表示数据流。{icons}图标风格。
深色背景，绿色/蓝色/橙色的组件配色。等宽字体标注。16:9 比例。
```

## 尺寸

`2752x1536` (16:9)
