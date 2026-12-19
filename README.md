# Python Minus Colon (PMC)

**Keep the indentation. Kill the colon.**

An experimental, mostly unserious Python dialect. Indentation is enough.

```python
def factorial(n)
    if n <= 1
        return 1
    return n * factorial(n - 1)

print(factorial(5))
```

## Run

Requires Python 3.10 or later. No dependencies.

```sh
python3 pmc.py hello.pmc
# 120
python3 pmc.py -c hello.pmc
python3 -m unittest
```

## Rules and limitations

- Block-header colons may be omitted before an indented suite.
- Dictionary, slice, lambda and annotation colons remain unchanged.
- Semicolon tokens are rejected.
- This is a tokenizer-based prototype, not a new Python parser. Ordinary colon-bearing headers (including inline suites) are currently accepted. Imports use ordinary Python; PMC module imports are not implemented.
- Do not run untrusted PMC files: they execute as ordinary Python code.

## Why?

Because indentation already tells us where the block begins.

Not a PEP. Not affiliated with Python or the Python Software Foundation.
