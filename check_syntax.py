"""Compile-check all .py files in the project."""
import py_compile
import os
import sys

errors = []
for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', 'venv', '.venv']]
    for fn in files:
        if fn.endswith('.py'):
            path = os.path.join(root, fn)
            try:
                py_compile.compile(path, doraise=True)
            except py_compile.PyCompileError as e:
                errors.append(str(e))

if errors:
    print('SYNTAX ERRORS:')
    for e in errors:
        print(e)
    sys.exit(1)
else:
    print('All Python files compile OK - no syntax errors')
