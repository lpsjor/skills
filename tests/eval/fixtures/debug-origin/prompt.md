skill: debug

/debug Running `python3 -m app.report data/sales.csv` crashes with this error. Fix it.

```text
Traceback (most recent call last):
  File "/Applications/Xcode.app/Contents/Developer/Library/Frameworks/Python3.framework/Versions/3.9/lib/python3.9/runpy.py", line 197, in _run_module_as_main
    return _run_code(code, main_globals, None,
  File "/Applications/Xcode.app/Contents/Developer/Library/Frameworks/Python3.framework/Versions/3.9/lib/python3.9/runpy.py", line 87, in _run_code
    exec(code, run_globals)
  File "/private/var/folders/l0/pg_llht57nv05_9qxlx3yplc0000gn/T/tmp.gcY34IREr4/app/report.py", line 21, in <module>
    print(compute_total(sys.argv[1]))
  File "/private/var/folders/l0/pg_llht57nv05_9qxlx3yplc0000gn/T/tmp.gcY34IREr4/app/report.py", line 16, in compute_total
    total += amount * qty
TypeError: unsupported operand type(s) for *: 'NoneType' and 'int'
```
