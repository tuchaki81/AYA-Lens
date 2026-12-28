import unittest
from memorial import format_issue,existing,sync,SITE

ROW=dict(id=2,kind='Hipótese',author='',title='Título de teste',body='Um registro de teste para conferir a publicação.',reply=1)
class Memorial(unittest.TestCase):
    def test_literal(self):
        data=format_issue(dict(ROW,body='Texto com marcação para a prova.\n```\nFecha #123'))
        self.assertEqual(data['body'].count('```'),2)
        self.assertIn('?id=1',data['body'])
        for k,v in [('title','@visitante'),('body','x'),('id',False),('reply',3)]:
            with self.assertRaises(ValueError):
                format_issue(dict(ROW,**{k:v}))
    def test_repeat(self):
        issues=[]
        def fake(url,token=None,payload=None):
            if url.startswith(SITE):
                self.assertIsNone(token)
                return dict(version=1,entries=[ROW],next=None)
            self.assertEqual(token,'test')
            if not payload:
                return issues
            issues.append(dict(payload,user=dict(login='github-actions[bot]'),state='closed'))
            return dict(number=1)
        sync('test',fake)
        issues[0]['title']='Reviewed'
        sync('test',fake)
        self.assertEqual(len(issues),1)
        self.assertFalse(existing([dict(issues[0],user=dict(login='other'))]))
