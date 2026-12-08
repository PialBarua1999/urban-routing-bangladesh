"""One-command reproduction using the current Python and a locked OR-Tools interpreter."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import venv

root=Path(__file__).resolve().parent
def interpreter(folder):
    return folder/("Scripts/python.exe" if os.name=="nt" else "bin/python")

def main():
    uv=shutil.which("uv")
    if uv:
        runner=[uv]
    else:
        env=root/".tools"
        if not interpreter(env).exists():
            venv.create(env,with_pip=True)
        py=str(interpreter(env))
        subprocess.run([py,"-m","pip","install","uv==0.13.9"],check=True)
        runner=[py,"-m","uv"]
    solver=root/"solver_env"
    subprocess.run([*runner,"sync","--locked","--python","3.12","--project",str(solver)],check=True)
    out=root/"reproduction"
    subprocess.run([sys.executable,str(root/"run_study.py"),"--solver-python",str(interpreter(solver/".venv")),
                    "--output",str(out),*sys.argv[1:]],check=True)
    # A custom output path can also be audited directly via verify_results.py.
    if "--output" not in sys.argv[1:]:
        subprocess.run([sys.executable,str(root/"verify_results.py"),str(out)],check=True)

if __name__=="__main__":
    main()
