# Python Minus Colon (PMC)

**Keep the indentation. Kill the colon.**

[![Tests](https://github.com/takaakik/python-minus-colon/actions/workflows/test.yml/badge.svg)](https://github.com/takaakik/python-minus-colon/actions/workflows/test.yml)

An experimental Python dialect that makes redundant block delimiters optional.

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

Python Minus Colon lets you omit that delimiter.

```python
if condition
    do_something()
```

When a compound statement has an indented body on a new line, PMC does not require a trailing colon as a block delimiter.

This is not a rejection of the colon itself. Colons in dictionaries, slices, type annotations, and lambda expressions remain valid.

For source-code generators that already track indentation, PMC removes the need to emit block-header colons. This is a simplification of textual code generation, not a claim of greater expressive power. AST-based Python code generation already avoids explicit punctuation management.

The objective is not to eliminate punctuation, but to eliminate unnecessary punctuation.

**Colons are permitted, but not required.**

PMC extends Python rather than restricting it. Existing Python code remains valid in the default mode, and colon-bearing and colon-free block headers may coexist in the same file.

```python
def factorial(n):
    if n <= 1
        return 1
    else:
        return n * factorial(n - 1)
```

For purists, strict mode is available.

## Official Position on One-Liners

Single-line compound statements are discouraged in PMC and forbidden in strict mode. They remain valid in the default mode for Python compatibility.

```python
if condition: do_something()
```

A block deserves its own line.

PMC is not designed to reduce the number of lines in a program. It is designed to reduce the number of unnecessary characters.

If you need a one-liner, use sed or awk.

If you insist, use Perl.

## Installation

Requires Python 3.10 or later. No runtime dependencies.

Install from PyPI:

```sh
python3 -m pip install python-minus-colon
```

Run a PMC file with the installed command:

```sh
pmc hello.pmc
pmc --strict factorial.pmc
```

The example files are available in the GitHub repository. To work with the source code, examples, and tests:

```sh
git clone https://github.com/takaakik/python-minus-colon.git
cd python-minus-colon
```

You can also invoke the installed module as `python3 -m pmc hello.pmc`, or run the examples from a source checkout as shown below.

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

### Compatibility and strict mode

The default mode accepts ordinary Python, including block-header colons, inline suites, and semicolons. Valid Python source is returned unchanged. You can run an existing Python file directly:

```sh
python3 pmc.py existing.py
```

To enforce PMC's preferred syntax, use strict mode:

```sh
python3 pmc.py --strict hello.pmc
```

Strict mode rejects block-header colons, inline suites, and semicolons used as statement separators. Colons in dictionaries, slices, type annotations, lambda expressions, and strings remain valid.

Print the translated Python source without executing it:

```sh
python3 pmc.py -c factorial.pmc
python3 pmc.py --strict -c factorial.pmc
```

### Tests

Run the tests.

```sh
python3 -m unittest
```

## Rules and Limitations

- In both modes, block-header colons may be omitted before an indented suite.
- The default mode preserves valid Python source, including existing block-header colons, inline suites, and semicolons.
- Strict mode (`--strict`) rejects block-header colons, inline suites, and semicolon tokens.
- Other uses of colons, such as dictionaries, slices, lambdas, type annotations, and strings, remain unchanged in both modes.
- This is a tokenizer-based preprocessor, not a new Python parser. Supported Python syntax depends on the installed Python version.
- Imports use ordinary Python. PMC module imports are not implemented.
- Do not run untrusted PMC files. They execute as ordinary Python code.

Not a PEP. Not affiliated with Python or the Python Software Foundation.
