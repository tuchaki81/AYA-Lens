import unittest,tempfile
from unittest.mock import patch
from lens005 import visit

class Test005(unittest.TestCase):
    def test_pair(self):
        r='{"verdict":"unknown","confidence":0.7}'
        with tempfile.TemporaryDirectory() as d, patch('builtins.input',side_effect=[r[:-1]+',"post":"27"}',r,r,r]):
            a=visit(72671,'A','manual',d+'/board',True)
            b=visit(72671,'B','manual',d+'/board')
            self.assertIsNone(a['inbox'])
            self.assertEqual(b['inbox'],'27')
            self.assertAlmostEqual(a['initial']['brier'],0.09)
    def test_private(self):
        with patch('builtins.input',return_value='{"verdict":"yes","confidence":1,"post":"17"}'):
            with self.assertRaises(ValueError):
                visit(72671,'A','manual')
