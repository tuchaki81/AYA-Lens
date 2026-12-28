"""Generate technical controls for both published pairs. No participant data."""
from pathlib import Path
import json
from publicar006 import SEEDS
from lens006 import audit

if __name__=='__main__':
    runs=[audit(s,j) for s in SEEDS for j in 'AB']
    Path('auditoria006.json').write_text(json.dumps(runs,indent=2)+'\n',encoding='utf8')
