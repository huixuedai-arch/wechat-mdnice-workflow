#!/usr/bin/env python3
"""Wrap an actual MDnice HTML export in a versioned article package. No network."""
import argparse,hashlib,json,re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote
class Images(HTMLParser):
    def __init__(self,html):
        super().__init__();self.urls=[];self.names=[];self.removals=[];self.html=html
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
        if tag=='img':
            d=dict(attrs);u=d.get('src','');self.urls.append(u)
            self.names.append(d.get('data-filename') or unquote(urlparse(u).path.rsplit('/',1)[-1]))
    def cleaned(self):
        out=self.html
        for start,end in reversed(self.removals):out=out[:start]+out[end:]
        return out
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--html',required=True);p.add_argument('--source-url',required=True);p.add_argument('--theme',default='MDnice export')
p.add_argument('--article-id',required=True);p.add_argument('--title',required=True);p.add_argument('--summary',default='');p.add_argument('--cover',type=int,help='Explicit 1-based image number; overrides filename detection');p.add_argument('--image-map',help='JSON array of {mdniceUrl,name}, in body order; preserve original filenames for opaque upload URLs');p.add_argument('--output',required=True)
a=p.parse_args();html=Path(a.html).read_text(encoding='utf-8');images=Images(html)
try:images.feed(html);html=images.cleaned()
except ValueError as e:p.error(str(e))
if urlparse(a.source_url).scheme!='https' or urlparse(a.source_url).netloc!='editor.mdnice.com':p.error('source-url 必须是实际 MDnice 页面')
if not re.fullmatch('[a-zA-Z0-9_-]{1,100}',a.article_id):p.error('article-id 只允许字母数字、横线、下划线')
if not 1<=len(a.title)<=64 or len(a.summary)>120:p.error('标题 1–64 字符，摘要最多 120 字符')
if not 1<=len(images.urls)<=50:p.error('需要 1–50 张图片')
if a.image_map:
    mapping=json.loads(Path(a.image_map).read_text(encoding='utf-8'))
    if not isinstance(mapping,list) or len(mapping)!=len(images.urls) or any(not isinstance(im,dict) or im.get('mdniceUrl')!=u for im,u in zip(mapping,images.urls)):p.error('image-map 必须与正文图片地址及顺序逐项一致')
    images.names=[im.get('name','') for im in mapping]
if any(not isinstance(n,str) or not n.strip() or len(n)>120 or '/' in n or '\\' in n for n in images.names):p.error('图片名称需为 1–120 字符文件名，不含目录')
candidates=[i for i,n in enumerate(images.names) if '封面' in n]
if a.cover is not None:
    if not 1<=a.cover<=len(images.urls):p.error('封面序号超出图片范围')
    cover=a.cover-1
elif len(candidates)>1:p.error('检测到多张“封面”图片，请用 --cover 指定序号，或只保留一张封面命名')
else:cover=candidates[0] if candidates else 0
if any(urlparse(u).scheme!='https' for u in images.urls):p.error('图片必须先上传到 MDnice 并获得 HTTPS 地址')
result=dict(schemaVersion=1,articleId=a.article_id,title=a.title,summary=a.summary,html=html,source=dict(kind='mdnice-rendered',url=a.source_url,theme=a.theme,htmlSha256=hashlib.sha256(html.encode()).hexdigest()),images=[dict(mdniceUrl=u,name=n) for u,n in zip(images.urls,images.names)],coverIndex=cover)
with Path(a.output).open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
print(a.output)
