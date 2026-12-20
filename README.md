# Python Minus Colon (PMC)

**Keep the indentation. Kill the colon.**

An experimental Python dialect that removes redundant block delimiters.

Indentation is enough.

```python
def factorial(n)
    if n <= 1
        return 1
    return n * factorial(n - 1)

print(factorial(5))
```

## The Zen of Python Minus Colon

- Indentation is enough.
- Redundancy is not readability.
- One block, one structural mechanism.
- Whitespace is syntax, not decoration.
- A new block deserves a new line.
- Fewer characters, not fewer lines.
- Code generation should be as simple as code writing.
- Colons are innocent until proven redundant.
- Compatibility is preferable to revolution.
- A small preprocessor is better than a large fork.

## Design Rationale

Python already uses indentation to define the structure of a block.

```python
if condition:
    do_something()
```

When a block begins on a new line, its indentation expresses the structural relationship between the header and the body. The trailing colon is redundant for this form of statement.

Python Minus Colon removes that delimiter.

```python
if condition
    do_something()
```

By requiring compound statements to have an indented body on a new line, PMC aims to eliminate the need for a trailing colon as a block delimiter.

This is not a rejection of the colon itself. Colons in dictionaries, slices, type annotations, and lambda expressions remain valid.

For source-code generators that already track indentation, PMC removes the need to emit block-header colons. This is a simplification of textual code generation, not a claim of greater expressive power. AST-based Python code generation already avoids explicit punctuation management.

The objective is not to eliminate punctuation, but to eliminate unnecessary punctuation.

## Official Position on One-Liners

Single-line compound statements are outside the intended PMC syntax.

```python
if condition: do_something()
```

A block deserves its own line.

PMC is not designed to reduce the number of lines in a program. It is designed to reduce the number of unnecessary characters.

If you need a one-liner, use sed or awk.

If you insist, use Perl.

## Installation

Requires Python 3.10 or later. No dependencies.

```sh
git clone https://github.com/takaakik/python-minus-colon.git
cd python-minus-colon
```

## Usage

Run the traditional Hello, world! example.

```bash
python3 pmc.py hello.pmc
```

Output:

```text
Hello, world!
```

For a more elaborate example, run the recursive factorial program.

```bash
python3 pmc.py factorial.pmc
```

Output:

```text
120
```
Run the tests.

```sh
python3 -m unittest
```

## Rules and Limitations

- Block-header colons may be omitted before an indented suite.
- Dictionary, slice, lambda and annotation colons remain unchanged.
- Semicolon tokens are rejected.
- This is a tokenizer-based prototype, not a new Python parser.
- Ordinary colon-bearing headers, including inline suites, are currently accepted by the prototype. Strict enforcement of the intended block syntax is planned.
- Imports use ordinary Python. PMC module imports are not implemented.
- Do not run untrusted PMC files. They execute as ordinary Python code.

Not a PEP. Not affiliated with Python or the Python Software Foundation.
