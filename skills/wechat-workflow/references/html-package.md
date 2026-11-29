# MDnice 正文片段与编码声明

只交付 MDnice 正文 HTML 片段，不要包含 html/head/body、script、iframe、style、link 或 base 标签。导出若含仅带 charset="utf-8"（或 utf8）的 META 编码声明，打包时移除；其他 META 一律拒绝。先清理编码声明，再计算最终 html 的 UTF-8 SHA-256；不要改变正文、内联样式、图片地址或顺序。

Deliver only the MDnice body HTML fragment, without html/head/body, script, iframe, style, link or base tags. Strip META tags only when their sole attribute is charset="utf-8" (or utf8); reject all other META tags. Calculate the UTF-8 SHA-256 of the final HTML after this cleanup. Preserve body content, inline styles, image URLs and order.

使用 scripts/build_package.py 生成包：编码声明清理发生在校验值计算前。插件也兼容带合法 UTF-8 声明的旧包，但仍先校验原始包的哈希，不放宽活动内容限制。

## 封面自动选择

封面规则：保留每张图片的原文件名到 images[].name。文件名含“封面”且仅有一张时，自动将其对应的正文图片索引写入 coverIndex；没有候选时默认第一张，多张候选时先明确选择，不猜测。显式指定封面优先，插件内仍可手动改选。MDnice 地址若已变成随机文件名，给打包工具 --image-map 传入按正文顺序的 [{mdniceUrl,name}] 映射；--cover 为从 1 开始的显式选择。封面必须对应包内图片，独立封面不能只按名称冒认为正文首图。此规则用于普通文章；贴图仍以第一张为封面。

Cover rule for ordinary articles: retain original filenames in images[].name. When exactly one filename contains “封面”, set coverIndex to that body image index. With no match, use the first image; with multiple matches, require an explicit choice. Explicit selection takes priority and users may still change it in the extension. For opaque MDnice upload URLs, pass --image-map with [{mdniceUrl,name}] in body order; --cover is a one-based explicit override. A separate cover must not be mistaken for the first body image. Image posts still use the first image as cover.
