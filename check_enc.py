"""
Re-encode all .py / .html / .js / .css files from cp1252 -> UTF-8.
Run once: python check_enc.py
"""
import os

EXTENSIONS = ('.py', '.html', '.js', '.css')
SKIP_DIRS  = {'.git', '__pycache__', 'venv', '.venv', 'node_modules'}

fixed = []
already_ok = []
errors = []

for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    for fn in files:
        if not fn.endswith(EXTENSIONS):
            continue
        path = os.path.join(root, fn)

        # 1. Try reading as UTF-8 first
        try:
            fh = open(path, encoding='utf-8')
            content = fh.read()
            fh.close()
            already_ok.append(path)
            continue
        except UnicodeDecodeError:
            pass

        # 2. Re-read as cp1252, write back as UTF-8
        try:
            fh = open(path, encoding='cp1252')
            content = fh.read()
            fh.close()
            fh2 = open(path, 'w', encoding='utf-8')
            fh2.write(content)
            fh2.close()
            fixed.append(path)
        except Exception as e:
            errors.append((path, str(e)))

print("Already UTF-8: " + str(len(already_ok)) + " files")
print("Fixed (cp1252->utf-8): " + str(len(fixed)) + " files")
if fixed:
    for f in fixed:
        print("  FIXED: " + f)
if errors:
    print("ERRORS:")
    for p, e in errors:
        print("  " + p + ": " + e)
