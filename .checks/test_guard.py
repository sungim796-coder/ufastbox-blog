from guard import compare, parse, body_text
from unittest import TestCase, main

class Cases(TestCase):
    def test_compare(self):
        base = ('original', ['원 제목'], body_text(parse('<article><h1>원 제목</h1><div class="tag">글</div><p>본문 내용</p></article>')))
        for title, body in [('원 제목','다른 글'),('새 제목','본문\n내용')]:
            post = ('new', [title], body)
            with self.assertRaises(SystemExit):
                compare([post], [base])
            with self.assertRaises(SystemExit):
                compare([post,base], [])
        compare([('new', ['원 제목 수정'], '본문 내용 일부 변경')], [base])
        with self.assertRaises(ValueError):
            compare([('new',['새 제목'],'')], [])

    def test_media(self):
        from media_guard import signature, same, Path, Image, frames
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'sample.png'
            image=Image.new('RGB',(200,100),'green')
            image.save(p)
            original=signature(p,False)
            image.resize((100,50)).save(p)
            self.assertTrue(same(original,signature(p,False)))
            Image.new('RGB',(100,50),'navy').save(p)
            self.assertFalse(same(original,signature(p,False)))
            a=Image.new('RGB',(48,144),'green')
            b=a.copy()
            self.assertTrue(same((b'1',a,None),(b'2',b,None)))
            b.paste('navy',(0,48,48,144))
            self.assertFalse(same((b'1',a,None),(b'2',b,None)))

if __name__ == '__main__':
    main()
