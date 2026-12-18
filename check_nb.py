import json

with open('analysis.ipynb','r') as f:
    nb = json.load(f)

code_cells = [c for c in nb['cells'] if c['cell_type']=='code']
executed   = sum(1 for c in code_cells if c.get('execution_count') is not None)
errored    = [c for c in code_cells if any(o.get('output_type')=='error'
                                            for o in c.get('outputs',[]))]

print(f'Code cells: {len(code_cells)}, executed: {executed}, errors: {len(errored)}')

if errored:
    for c in errored:
        for o in c['outputs']:
            if o.get('output_type') == 'error':
                src = ''.join(c['source'])[:80].replace('\n',' ')
                print(f'  ERROR: {o["ename"]}: {o["evalue"][:200]}')
                print(f'  Cell: {src}')
else:
    print('All cells executed without errors.')

# Show s7 chart files
import os
charts = [f for f in os.listdir('output/charts') if f.startswith('s7_')]
print(f'\nSection 7 charts saved ({len(charts)}):')
for c in sorted(charts):
    sz = os.path.getsize(f'output/charts/{c}') // 1024
    print(f'  {c}  ({sz} KB)')

# Print text output from s7 key cells
s7_cells = [c for c in code_cells if c.get('execution_count', 0) and
            c.get('execution_count', 0) > 23]
print(f'\nSection 7 cells (exec count > 23): {len(s7_cells)}')
for c in s7_cells:
    for o in c.get('outputs', []):
        txt = ''.join(o.get('text', ''))
        if txt.strip():
            print('---')
            print(txt[:600])
