"""Build GS_Paper2_Notes.html and .pdf from src/ parts."""
import pathlib, subprocess, sys
root = pathlib.Path(__file__).parent
subprocess.run([sys.executable, str(root/"src/gen_expected.py")], check=True)
parts = ["00_head","01_cover","02_unit2","03a_unit3","03b_unit3","04_unit4","06_unit6","07_unit7","08_pyq","09_expected"]
html = "".join((root/f"src/{p}.html").read_text(encoding="utf-8") for p in parts)
out = root/"GS_Paper2_Notes_Bilingual.html"; out.write_text(html, encoding="utf-8")
subprocess.run(["node", str(root/"render.js")], check=True)
print("built")
