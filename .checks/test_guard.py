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

if __name__ == '__main__':
    main()
