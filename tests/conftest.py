import sys
from pathlib import Path

# permite "import contador" ao rodar pytest da raiz ou da pasta tests/
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
