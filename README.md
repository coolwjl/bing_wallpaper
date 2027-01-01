# Bing Wallpaper

> 数据缓存开始时间: 2026/12/20
>
> 多国家/地区版本，数据来自必应官方 API，每天北京时间 00:10 自动更新。

![倒映在谢泽里湖群中的勃朗峰山群，夏慕尼，上萨瓦省，法国](https://cn.bing.com/th?id=OHR.BlancMassif_ZH-CN6091760978_1920x1080.webp)
Today: [倒映在谢泽里湖群中的勃朗峰山群，夏慕尼，上萨瓦省，法国](https://cn.bing.com/th?id=OHR.BlancMassif_ZH-CN6091760978_1920x1080.webp) - 群峰挺立，湖光映照

## 接口

接口地址：

```html
https://raw.githubusercontent.com/coolwjl/bing_wallpaper/main/
```

请求方式：

```html
https://raw.githubusercontent.com/coolwjl/bing_wallpaper/main/JSON/<mkt>/<year>/<month>/<day>.json
```

参数说明

| 参数 | 类型 | 说明 |
| - | - | - |
| mkt | str | 市场代码（国家/地区），例如：zh-CN、en-US、ja-JP |
| year | str | 4位年份, 例如：2026 |
| month | str | 2位月份, 例如：02、12 |
| day | str | 2位日期, 例如：02、25 |

例如

[https://raw.githubusercontent.com/coolwjl/bing_wallpaper/main/JSON/zh-CN/2026/12/20.json](https://raw.githubusercontent.com/coolwjl/bing_wallpaper/main/JSON/zh-CN/2026/12/20.json)

## 可用市场

| 市场 | 地区 |
| - | - |
| zh-CN | 中国大陆（中文，含 main_text） |
| en-US | 美国（英语） |
| en-GB | 英国（英语） |
| en-CA | 加拿大（英语） |
| ja-JP | 日本（日语） |
| de-DE | 德国（德语） |
| fr-FR | 法国（法语） |
| it-IT | 意大利（意大利语） |
| es-ES | 西班牙（西班牙语） |
| pt-BR | 巴西（葡萄牙语） |
| hi-IN | 印度（英语） |

> 说明：`main_text` 来自必应官方 `QuickFact` 字段，目前仅 `zh-CN` 市场有值，其余市场为空（必应官方未提供）。

## 返回数据

```json
{
    "date": "2026-12-20",
    "headline": "温暖极夜",
    "title": "哈姆诺伊上空的北极光，挪威",
    "description": "绿色光带在挪威罗弗敦群岛上空舞动，照亮了白雪覆盖的群峰与深色海水之间的渔村哈姆诺伊（Hamnøy）。在今天的图片中，传统渔民小屋点亮了海岸线，映照出当地数百年来由渔业传统塑造的生活方式。冬至前后，群岛会迎来极夜，太阳连续数周停留在地平线以下。虽然夜空中可能出现北极光，但柔和的暮光也会持续数小时，为大地染上蓝色、粉色、橙色和紫色。在陡峭的山峦与绚丽的极光之下，这座渔村体现了罗弗敦群岛居民与大海之间绵延至今的深厚联系。",
    "image_url": "https://cn.bing.com/th?id=OHR.Hamnoy_ZH-CN5658619076_1920x1080.webp",
    "image_url_jpg": "https://cn.bing.com/th?id=OHR.Hamnoy_ZH-CN5658619076_1920x1200.jpg&rf=LaDigue_1920x1200.jpg",
    "image_url_uhd": "https://cn.bing.com/th?id=OHR.Hamnoy_ZH-CN5658619076_UHD.jpg",
    "main_text": "极光的绿色光芒来自地球高层大气中的氧；来自太空的带电粒子使氧受激发光。",
    "copyright": "哈姆诺伊上空的北极光，挪威 (© Piotr Krzeslak/Shutterstock)",
    "urlbase": "/th?id=OHR.Hamnoy_ZH-CN5658619076",
    "hsh": "dd12eb113fc1bffe604811614e7bb867"
}
```

字段说明

| 字段 | 说明 |
| - | - |
| date | 日期，取自必应官方 `Ssd` 字段 |
| headline | 标题短语（如：温暖极夜） |
| title | 壁纸标题 |
| description | 必应官方简介 |
| image_url | 1920x1080 WebP 图片地址 |
| image_url_jpg | 1920x1200 JPG 图片地址 |
| image_url_uhd | 4K UHD 图片地址 |
| main_text | 知识速览（QuickFact，仅中文市场有值） |
| copyright | 版权信息（标题 + © 作者） |
| urlbase | 图片 URL 基址 |
| hsh | 图片哈希（32 位） |

UpdateTime：2027-01-02 06:10:18
