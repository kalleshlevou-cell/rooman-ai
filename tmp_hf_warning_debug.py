import warnings
from pathlib import Path

warnings.simplefilter('always', UserWarning)
with warnings.catch_warnings(record=True) as w:
    try:
        from sentence_transformers import SentenceTransformer
        SentenceTransformer('all-MiniLM-L6-v2')
    except Exception as e:
        print('ERROR:', e)
    print('Captured warnings:', len(w))
    for i, warning in enumerate(w, 1):
        print('--- Warning', i)
        print('message:', warning.message)
        print('category:', warning.category)
        print('filename:', warning.filename)
        print('lineno:', warning.lineno)
        print('line:', warning.line)
        print('stack summary:')
        import traceback
        traceback.print_stack(warning.filename)
