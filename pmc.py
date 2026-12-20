#!/usr/bin/env python3
"""Python Minus Colon: indentation is enough."""
import argparse
import io
import sys
import tokenize
from pathlib import Path

HEADS = {
    'if', 'elif', 'else', 'for', 'while', 'def', 'class',
    'try', 'except', 'finally', 'with', 'async',
}
SOFT_HEADS = {'match', 'case'}
IGNORED = {tokenize.NL, tokenize.COMMENT}
FSTRING_START = getattr(tokenize, 'FSTRING_START', -1)
FSTRING_END = getattr(tokenize, 'FSTRING_END', -1)


def syntax_error(message, token, filename):
    row, col = token.start
    return SyntaxError(message, (filename, row, col + 1, token.line))


def block_colon(statement):
    """Find a top-level colon that is not part of a lambda expression."""
    depth = 0
    lambdas = 0
    fstrings = 0
    for token in statement:
        if token.type == FSTRING_START:
            fstrings += 1
        elif token.type == FSTRING_END:
            fstrings -= 1
        if fstrings:
            continue
        if token.type == tokenize.OP:
            if token.string in ('(', '[', '{'):
                depth += 1
            elif token.string in (')', ']', '}'):
                depth -= 1
            elif token.string == ':' and depth == 0:
                if lambdas:
                    lambdas -= 1
                else:
                    return token
        elif token.type == tokenize.NAME and token.string == 'lambda' and depth == 0:
            lambdas += 1
    return None


def translate(source, filename='<pmc>', *, strict=False):
    """Translate PMC to validated Python without changing line numbers.

    By default, valid Python is returned unchanged. Strict mode additionally
    forbids block-header colons, inline suites and semicolon tokens.
    """
    if not strict:
        try:
            compile(source, filename, 'exec', dont_inherit=True)
        except SyntaxError:
            pass
        else:
            return source

    lines = source.split('\n')
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except tokenize.TokenError as exc:
        message, (row, col) = exc.args
        line = lines[row - 1] if 0 < row <= len(lines) else ''
        raise SyntaxError(message, (filename, row, col + 1, line)) from None
    except SyntaxError as exc:
        exc.filename = filename
        raise

    statement = []
    edits = []
    scopes = []
    next_is_match = False
    for index, token in enumerate(tokens):
        if token.type == tokenize.INDENT:
            scopes.append(next_is_match)
            next_is_match = False
        elif token.type == tokenize.DEDENT:
            scopes.pop()
        elif token.type == tokenize.NEWLINE:
            if not statement:
                continue
            following = next(
                (tokens[i] for i in range(index + 1, len(tokens))
                 if tokens[i].type not in IGNORED),
                None,
            )
            has_body = following is not None and following.type == tokenize.INDENT
            head = statement[0].string
            is_header = head in HEADS or (
                head in SOFT_HEADS and (
                    has_body or (head == 'case' and scopes and scopes[-1])
                )
            )
            if is_header:
                colon = block_colon(statement)
                if colon is not None and strict:
                    message = (
                        'Unnecessary colon. Indentation is enough.'
                        if colon is statement[-1]
                        else 'A block deserves its own line.'
                    )
                    raise syntax_error(message, colon, filename)
                if colon is None:
                    edits.append(statement[-1].end)
                next_is_match = has_body and head == 'match'
            statement = []
        elif token.type not in IGNORED and token.type != tokenize.ENDMARKER:
            if strict and token.type == tokenize.OP and token.string == ';':
                raise syntax_error('PMC does not allow semicolons', token, filename)
            statement.append(token)

    for row, col in reversed(edits):
        lines[row - 1] = lines[row - 1][:col] + ':' + lines[row - 1][col:]
    translated = '\n'.join(lines)
    # Validate here as well as when executing, so -c rejects invalid PMC.
    try:
        compile(translated, filename, 'exec', dont_inherit=True)
    except SyntaxError as exc:
        # Report original PMC source instead of a line with an inserted colon.
        original = source.split('\n')
        if exc.lineno and 0 < exc.lineno <= len(original):
            exc.text = original[exc.lineno - 1]
            if exc.offset is not None and exc.offset > 0:
                exc.offset = min(exc.offset, len(exc.text) + 1)
            if exc.end_lineno == exc.lineno and exc.end_offset is not None and exc.end_offset > 0:
                exc.end_offset = min(exc.end_offset, len(exc.text) + 1)
        raise
    return translated

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('-c', '--compile', action='store_true', help='print translated Python')
    parser.add_argument('--strict', action='store_true',
                        help='reject block-header colons, inline suites and semicolons')
    parser.add_argument('file', type=Path)
    parser.add_argument('args', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    with tokenize.open(args.file) as f:
        source = translate(f.read(), filename=str(args.file), strict=args.strict)
    if args.compile:
        print(source, end='')
    else:
        sys.argv = [str(args.file), *args.args]
        sys.path.insert(0, str(args.file.resolve().parent))
        exec(compile(source, str(args.file), 'exec'), {'__name__': '__main__', '__file__': str(args.file), '__package__': None})

if __name__ == '__main__':
    main()
