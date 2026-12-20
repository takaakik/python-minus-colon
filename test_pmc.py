import unittest
import sys
import subprocess
import tempfile
from pathlib import Path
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
        src = 'x = 1; y = 2\n'
        self.assertEqual(translate(src), src)
        with self.assertRaisesRegex(SyntaxError, 'PMC does not allow semicolons'):
            translate(src, strict=True)
    def test_string(self):
        src = 'print("if x: ;")\n'
        self.assertEqual(translate(src), src)

class TestStrictPMC(unittest.TestCase):
    def test_redundant_colon(self):
        for src in (
            'if True:\n    pass\n',
            'def f(x: int):\n    pass\n',
            'match 1:\n    case 1\n        pass\n',
            'match 1\n    case 1:\n        pass\n',
            'if lambda: True:\n    pass\n',
        ):
            with self.subTest(src=src), self.assertRaisesRegex(SyntaxError, 'Unnecessary colon'):
                translate(src, strict=True)

    def test_inline_suite(self):
        for src in (
            'if True: pass\n',
            'def f(): return 1\n',
            'if (\n    True\n): pass\n',
            'match [0]\n    case [0]: print(1)\n',
            'if lambda: True: pass\n',
        ):
            with self.subTest(src=src), self.assertRaisesRegex(SyntaxError, 'A block deserves its own line'):
                translate(src, strict=True)

    def test_lambda_header(self):
        source = 'if lambda: True\n    pass\n'
        self.assertEqual(translate(source, strict=True), 'if lambda: True:\n    pass\n')

    def test_soft_keyword_annotations(self):
        source = 'match: int = 1\ncase: int = 2\nmatch = lambda: 3\ncase = {1: 2}\n'
        self.assertEqual(translate(source, strict=True), source)

    def test_semicolon_inside_string(self):
        source = 's = "a;b"\n'
        self.assertEqual(translate(source, strict=True), source)

    def test_async(self):
        source = (
            'async def f(it, cm)\n'
            '    async for x in it\n'
            '        async with cm\n'
            '            await x()\n'
            '    try\n'
            '        pass\n'
            '    except ValueError\n'
            '        pass\n'
            '    finally\n'
            '        pass\n'
        )
        compile(translate(source, strict=True), '<test>', 'exec')

    def test_comment_blank_and_no_final_newline(self):
        source = 'if True # comment\n\n    # another comment\n    pass'
        self.assertEqual(translate(source, strict=True), 'if True: # comment\n\n    # another comment\n    pass')

    def test_preserves_formfeed_and_unicode_separator(self):
        source = 'msg = "a\u2028b"\nif msg\n\f    pass\n'
        self.assertEqual(translate(source, strict=True), 'msg = "a\u2028b"\nif msg:\n\f    pass\n')

    def test_error_line_and_filename(self):
        with self.assertRaises(SyntaxError) as ctx:
            translate('# comment\nif True:\n    pass\n', filename='demo.pmc', strict=True)
        self.assertEqual(ctx.exception.lineno, 2)
        self.assertEqual(ctx.exception.filename, 'demo.pmc')

    def test_missing_body(self):
        with self.assertRaises(SyntaxError):
            translate('if True\nprint(1)\n', strict=True)

    def test_invalid_python(self):
        with self.assertRaises(SyntaxError):
            translate('x =\n', strict=True)

    def test_all_other_headers(self):
        source = (
            'class C\n'
            '    def f(self, x: int) -> int\n'
            '        if x > 1\n'
            '            return x\n'
            '        elif x == 1\n'
            '            return 1\n'
            '        else\n'
            '            while x < 1\n'
            '                for i in [1]\n'
            '                    x += i\n'
            '            return x\n'
            'with open(__file__) as f\n'
            '    pass\n'
        )
        compile(translate(source, strict=True), '<test>', 'exec')

    @unittest.skipIf(sys.version_info < (3, 11), "except* requires Python 3.11")
    def test_exception_groups(self):
        source = 'try\n    pass\nexcept* ValueError\n    pass\n'
        compile(translate(source, strict=True), '<test>', 'exec')

    def test_fstring_and_slice(self):
        source = 'if f"{3:02d}" == "03"\n    print([1, 2][0:1])\n'
        self.assertEqual(translate(source, strict=True), 'if f"{3:02d}" == "03":\n    print([1, 2][0:1])\n')

    def test_nested_match(self):
        source = (
            'match 1\n'
            '    case 1\n'
            '        match = 2\n'
            '        case: int = 3\n'
            '        match match\n'
            '            case 2\n'
            '                pass\n'
            '    case _\n'
            '        pass\n'
        )
        compile(translate(source, strict=True), '<test>', 'exec')

    def test_crlf(self):
        source = 'if True\r\n    pass\r\n'
        self.assertEqual(translate(source, strict=True), 'if True:\r\n    pass\r\n')

    def test_cli(self):
        pmc = Path(__file__).with_name('pmc.py')
        with tempfile.TemporaryDirectory() as directory:
            script = Path(directory) / 'sample.pmc'
            script.write_text('def main()\n    print("Hello, world!")\nmain()\n', encoding='utf-8')
            result = subprocess.run([sys.executable, str(pmc), '--strict', str(script)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, 'Hello, world!\n')
            result = subprocess.run([sys.executable, str(pmc), '--strict', '-c', str(script)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('def main():', result.stdout)
            script.write_text('if True: pass\n', encoding='utf-8')
            result = subprocess.run([sys.executable, str(pmc), '--strict', '-c', str(script)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, '')
            self.assertIn('A block deserves its own line.', result.stderr)


class TestCompatiblePMC(unittest.TestCase):
    def test_python_unchanged(self):
        sources = (
            'if True:\n    pass\n',
            'if True: pass\n',
            'def f(): return 1\n',
            'if lambda: True: pass\n',
            'match [0]:\n    case [0]: print(1); print(2)\n',
            'case: int = 5; match: int = 1\n',
            'def f(x: int) -> int:\n    return x\n',
        )
        for src in sources:
            with self.subTest(src=src):
                self.assertEqual(translate(src), src)

    def test_mixed_syntax(self):
        src = (
            'def factorial(n):\n'
            '    if n <= 1\n'
            '        return 1\n'
            '    else:\n'
            '        return n * factorial(n - 1)\n'
            'result = factorial(5); other = factorial(3)\n'
        )
        ns = {}
        exec(translate(src), ns)
        self.assertEqual((ns['result'], ns['other']), (120, 6))
        with self.assertRaisesRegex(SyntaxError, 'Unnecessary colon'):
            translate(src, strict=True)

    def test_mixed_match(self):
        src = 'match 1:\n    case 1\n        result = 42\n    case _: result = 0\n'
        ns = {}
        exec(translate(src), ns)
        self.assertEqual(ns['result'], 42)

    def test_colonless_match_with_inline_case(self):
        src = 'match 1\n    case 1: result = 42\n'
        ns = {}
        exec(translate(src), ns)
        self.assertEqual(ns['result'], 42)

    def test_compound_after_comment(self):
        src = 'def f(): # comment\n    if True # comment\n        return 1\n'
        self.assertEqual(translate(src), 'def f(): # comment\n    if True: # comment\n        return 1\n')

    def test_cli_default_and_strict(self):
        pmc = Path(__file__).with_name('pmc.py')
        with tempfile.TemporaryDirectory() as directory:
            script = Path(directory) / 'sample.py'
            legacy = 'if True: print("hello"); print("world")\n'
            script.write_text(legacy, encoding='utf-8')
            result = subprocess.run([sys.executable, str(pmc), str(script)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, 'hello\nworld\n')
            result = subprocess.run([sys.executable, str(pmc), '-c', str(script)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, legacy)
            result = subprocess.run([sys.executable, str(pmc), '--strict', str(script)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)

if __name__ == '__main__':
    unittest.main()
