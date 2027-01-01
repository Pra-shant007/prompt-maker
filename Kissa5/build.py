"""Rebuild the private Claude bundle with Python 3. No third-party packages."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json
root=Path(__file__).resolve().parent
manifest=json.loads((root/'manifest.json').read_text('utf8'))
out=root/'Kissa-Studio-5.2.mcpb'
with ZipFile(out,'w',ZIP_DEFLATED) as z:
 for name in ['manifest.json','server/index.js','server/kissa.py','README.txt']:
  z.write(root/name,name)
with ZipFile(out) as z:
 assert z.testzip() is None and manifest['server']['entry_point'] in z.namelist()
print(out)
