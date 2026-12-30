from pathlib import Path
import sys
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'app'))
import models
models.store=root.parent/'Nightfall4'/'.nightfall'
assert models.here==root/'app'
import main
if __name__=='__main__':
 try:main.main()
 except (EOFError,KeyboardInterrupt):print('Closed.')
 except Exception as e:print(e);sys.exit(1)
