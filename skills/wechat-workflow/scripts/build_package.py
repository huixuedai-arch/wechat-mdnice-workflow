#!/usr/bin/env python3
"""Wrap an actual MDnice HTML export in a versioned article package. No network."""
import argparse,hashlib,json,re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse
class Images(HTMLParser):
    def __init__(self,html):
        super().__init__();self.urls=[];self.removals=[];self.html=html
        self.offsets=[0]
        for m in re.finditer('\n',html):self.offsets.append(m.end())
    def handle_starttag(self,tag,attrs):
        if tag=='meta':
            if len(attrs)!=1 or attrs[0][0]!='charset' or not re.fullmatch(r'utf-?8',(attrs[0][1] or '').strip(),re.I):
                raise ValueError('不支持的 META：仅允许 UTF-8 编码声明；请只导出 MDnice 正文片段')
            line,col=self.getpos();start=self.offsets[line-1]+col
            self.removals.append((start,start+len(self.get_starttag_text())))
        if tag in ('html','head','body','script','iframe','style','link','base'):
            raise ValueError('请只导出 MDnice 正文片段，不包含 '+tag+' 标签')
        if tag=='img':self.urls.append(dict(attrs).get('src',''))
    def cleaned(self):
        out=self.html
        for start,end in reversed(self.removals):out=out[:start]+out[end:]
        return out
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--html',required=True);p.add_argument('--source-url',required=True);p.add_argument('--theme',default='MDnice export')
p.add_argument('--article-id',required=True);p.add_argument('--title',required=True);p.add_argument('--summary',default='');p.add_argument('--cover',type=int,default=1,help='1-based body image number');p.add_argument('--output',required=True)
a=p.parse_args();html=Path(a.html).read_text(encoding='utf-8');images=Images(html)
try:images.feed(html);html=images.cleaned()
except ValueError as e:p.error(str(e))
if urlparse(a.source_url).scheme!='https' or urlparse(a.source_url).netloc!='editor.mdnice.com':p.error('source-url 必须是实际 MDnice 页面')
if not re.fullmatch('[a-zA-Z0-9_-]{1,100}',a.article_id):p.error('article-id 只允许字母数字、横线、下划线')
if not 1<=len(a.title)<=64 or len(a.summary)>120:p.error('标题 1–64 字符，摘要最多 120 字符')
if not 1<=len(images.urls)<=50 or not 1<=a.cover<=len(images.urls):p.error('需要 1–50 张图片和有效封面序号')
if any(urlparse(u).scheme!='https' for u in images.urls):p.error('图片必须先上传到 MDnice 并获得 HTTPS 地址')
result=dict(schemaVersion=1,articleId=a.article_id,title=a.title,summary=a.summary,html=html,source=dict(kind='mdnice-rendered',url=a.source_url,theme=a.theme,htmlSha256=hashlib.sha256(html.encode()).hexdigest()),images=[dict(mdniceUrl=u) for u in images.urls],coverIndex=a.cover-1)
with Path(a.output).open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
print(a.output)
