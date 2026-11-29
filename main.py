"""Single entry point for the course-aligned experiment and its artifacts."""
import os
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR', str(Path('.cache/matplotlib').resolve()))
from src.experiment import main

if __name__ == '__main__':
    import argparse
    import hashlib
    import json
    from pathlib import Path
    from zipfile import ZipFile, ZIP_DEFLATED
    import pandas as pd
    from src.config import DATASETS
    from src.datasets import load_dataset
    from scripts.report import main as report

    options=argparse.ArgumentParser(add_help=False)
    options.add_argument('--output',type=Path,default=Path('results'))
    options.add_argument('--acquire-only',action='store_true')
    options.add_argument('--report-only',action='store_true')
    options.add_argument('--resume',action='store_true')
    args,_=options.parse_known_args()
    main()
    if not args.acquire_only:
        out=args.output
        pd.DataFrame([load_dataset(d)[3] for d in DATASETS]).to_csv(out/'datasets.csv',index=False)
        data_hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in sorted(Path('data/raw').glob('*/*')) if p.is_file()}
        (out/'data_sha256.json').write_text(json.dumps(data_hashes,indent=2),encoding='utf-8')
        if not args.report_only and not args.resume:
            env=json.loads((out/'environment.json').read_text())
            with ZipFile(out/'execution_sources.zip','w',ZIP_DEFLATED) as archive:
                for name in env['source_sha256']:archive.write(name,Path(name).as_posix())
        report(out)
