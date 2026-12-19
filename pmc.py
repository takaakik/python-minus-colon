#!/usr/bin/env python3
"""Python Minus Colon: indentation is enough."""
import argparse
import io
import sys
import tokenize
from pathlib import Path

HEADS = {'if', 'elif', 'else', 'for', 'while', 'def', 'class', 'try', 'except', 'finally', 'with', 'async', 'match', 'case'}

def translate(source):
    lines = source.splitlines(keepends=True)
    statement = []
    edits = []
    pending = None
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type == tokenize.OP and token.string == ';':
            raise SyntaxError('PMC does not allow semicolons', ('<pmc>', *token.start[:1], token.start[1]+1, token.line))
        if token.type == tokenize.INDENT:
            if pending is not None:
                edits.append(pending)
            pending = None
        elif token.type not in (tokenize.NL, tokenize.COMMENT, tokenize.NEWLINE):
            pending = None
        if token.type == tokenize.NEWLINE:
            if statement and statement[0].string in HEADS:
                last = statement[-1]
                if last.string != ':':
                    pending = last.end
            statement = []
        elif token.type not in (tokenize.NL, tokenize.COMMENT, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER):
            statement.append(token)
    for row, col in reversed(edits):
        lines[row-1] = lines[row-1][:col] + ':' + lines[row-1][col:]
    return ''.join(lines)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('-c', '--compile', action='store_true', help='print translated Python')
    parser.add_argument('file', type=Path)
    parser.add_argument('args', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    with tokenize.open(args.file) as f:
        source = translate(f.read())
    if args.compile:
        print(source, end='')
    else:
        sys.argv = [str(args.file), *args.args]
        sys.path.insert(0, str(args.file.resolve().parent))
        exec(compile(source, str(args.file), 'exec'), {'__name__': '__main__', '__file__': str(args.file), '__package__': None})

if __name__ == '__main__':
    main()
