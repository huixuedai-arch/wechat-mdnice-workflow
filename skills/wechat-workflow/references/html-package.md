# MDnice 正文片段与编码声明

只交付 MDnice 正文 HTML 片段，不要包含 html/head/body、script、iframe、style、link 或 base 标签。导出若含仅带 charset="utf-8"（或 utf8）的 META 编码声明，打包时移除；其他 META 一律拒绝。先清理编码声明，再计算最终 html 的 UTF-8 SHA-256；不要改变正文、内联样式、图片地址或顺序。

Deliver only the MDnice body HTML fragment, without html/head/body, script, iframe, style, link or base tags. Strip META tags only when their sole attribute is charset="utf-8" (or utf8); reject all other META tags. Calculate the UTF-8 SHA-256 of the final HTML after this cleanup. Preserve body content, inline styles, image URLs and order.

使用 scripts/build_package.py 生成包：编码声明清理发生在校验值计算前。插件也兼容带合法 UTF-8 声明的旧包，但仍先校验原始包的哈希，不放宽活动内容限制。
