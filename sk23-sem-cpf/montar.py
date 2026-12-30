"""Junta motor.js, exemplo.txt e molde.html em esconder.html. O aluno só precisa do arquivo pronto."""
from pathlib import Path
import json
A = Path(__file__).resolve().parent
t = (A / "molde.html").read_text(encoding="utf-8")
t = t.replace("/*MOTOR*/", (A / "motor.js").read_text(encoding="utf-8").split("if (typeof module")[0].strip())
t = t.replace("/*EXEMPLO*/", json.dumps((A / "exemplo.txt").read_text(encoding="utf-8").strip(), ensure_ascii=False))
(A / "esconder.html").write_text(t, encoding="utf-8")
print("esconder.html pronto")
