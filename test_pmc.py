import unittest
from pmc import translate

class TestPMC(unittest.TestCase):
    def test_blocks(self):
        src = 'def f(x: int)\n    if x # comment\n        return {"a": x}\n    else\n        return [1, 2][0:1]\n'
        ns = {}
        exec(translate(src), ns)
        self.assertEqual(ns['f'](1), {'a': 1})
        self.assertEqual(ns['f'](0), [1])
    def test_multiline(self):
        compile(translate('if (\n    True\n)\n    pass\n'), '<test>', 'exec')
    def test_soft_keywords(self):
        src = 'match = 1\ncase = 2\n'
        self.assertEqual(translate(src), src)
    def test_match(self):
        compile(translate('match 1\n    case 1\n        pass\n'), '<test>', 'exec')
    def test_semicolon(self):
        with self.assertRaises(SyntaxError):
            translate('x = 1; y = 2\n')
    def test_string(self):
        src = 'print("if x: ;")\n'
        self.assertEqual(translate(src), src)

if __name__ == '__main__':
    unittest.main()
