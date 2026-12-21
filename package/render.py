"""Render the original figures from the companion scripts and inputs."""
from pathlib import Path
import os
import subprocess
import sys

HERE=Path(__file__).resolve().parent
FOLDER=HERE/"Figures"
DEST=Path(os.environ.get("FIGURE_OUTPUT",FOLDER/"rendered")).resolve()


def main():
    env=dict(os.environ,FIGURE_OUTPUT=str(DEST))
    if "NUMERIC_RESULTS" in env:
        env["NUMERIC_RESULTS"]=str(Path(env["NUMERIC_RESULTS"]).resolve())
    for script in sorted(FOLDER.glob("fig*.py")):
        print("Rendering",script.name,flush=True)
        subprocess.run([sys.executable,"-B",str(script)],env=env,check=True)
    missing=[n for n in range(1,28) if not (DEST/f"fig{n}.png").is_file()]
    if missing:
        raise RuntimeError(f"Missing figures {missing}")
    print("Rendered all 27 figures.")


if __name__=="__main__":
    main()
