import unittest,tempfile,subprocess,json
from pathlib import Path
TOOL=Path(__file__).resolve().parents[1]/'skills/wechat-workflow/scripts/build_package.py'
class CoverTests(unittest.TestCase):
 def build(self,urls,names=None,cover=None):
  with tempfile.TemporaryDirectory() as d:
   d=Path(d);(d/'in.html').write_text(''.join('<img src="'+u+'">' for u in urls))
   cmd=['python3',str(TOOL),'--html',str(d/'in.html'),'--source-url','https://editor.mdnice.com/?outId=test','--article-id','test','--title','Test','--output',str(d/'out.json')]
   if names is not None:
    (d/'map.json').write_text(json.dumps([{'mdniceUrl':u,'name':n} for u,n in zip(urls,names)]));cmd+=['--image-map',str(d/'map.json')]
   if cover is not None:cmd+=['--cover',str(cover)]
   p=subprocess.run(cmd,capture_output=True,text=True);return p,json.loads((d/'out.json').read_text()) if (d/'out.json').exists() else None
 def test_unique_url(self):
  p,a=self.build(['https://example.org/a.jpg','https://example.org/%E5%B0%81%E9%9D%A2.jpg']);self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(a['coverIndex'],1);self.assertEqual(a['images'][1]['name'],'封面.jpg')
 def test_original_filename_map(self):
  p,a=self.build(['https://example.org/uuid1.jpg','https://example.org/uuid2.jpg'],['01.jpg','封面 横版.jpg']);self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(a['coverIndex'],1)
 def test_no_candidate(self):
  p,a=self.build(['https://example.org/a.jpg','https://example.org/b.jpg']);self.assertEqual(a['coverIndex'],0)
 def test_ambiguous(self):
  p,a=self.build(['https://example.org/a.jpg','https://example.org/b.jpg'],['封面横版.jpg','封面方版.jpg']);self.assertNotEqual(p.returncode,0);self.assertIsNone(a);self.assertIn('多张',p.stderr)
 def test_explicit_priority(self):
  p,a=self.build(['https://example.org/a.jpg','https://example.org/b.jpg'],['封面横版.jpg','封面方版.jpg'],2);self.assertEqual(a['coverIndex'],1)
 def test_explicit_overrides_unique(self):
  p,a=self.build(['https://example.org/a.jpg','https://example.org/b.jpg'],['a.jpg','封面.jpg'],1);self.assertEqual(a['coverIndex'],0)
 def test_invalid_index(self):
  p,a=self.build(['https://example.org/a.jpg'],cover=2);self.assertNotEqual(p.returncode,0)
 def test_query_does_not_name_cover(self):
  p,a=self.build(['https://example.org/a.jpg','https://example.org/b.jpg?note=封面']);self.assertEqual(a['coverIndex'],0)
if __name__=='__main__':unittest.main()
