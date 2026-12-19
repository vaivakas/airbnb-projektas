"""Paleidžia visą projektą: atsisiuntimas, valymas, ataskaita, paveikslai.

Paleidimas:  python src/run_all.py
"""

import os
import subprocess
import sys

from download import PROJECT

PYTHON = sys.executable  # tas pats Python, kuriuo paleistas šis failas

STEPS = {
    "Tikrinami valymo funkcijų pavyzdžiai": [PYTHON, "-m", "doctest", "src/cleaning.py"],
    "Atsisiunčiami duomenys": [PYTHON, "src/download.py"],
    "Kuriamos tvarkingos lentelės": [PYTHON, "src/prepare.py"],
    "Paleidžiama kokybės ataskaita": [
        PYTHON, "-m", "nbconvert", "--to", "notebook", "--execute", "--inplace", "--ExecutePreprocessor.timeout=300",
        "notebooks/01_quality.ipynb",
    ],
    "Piešiami paveikslai": [PYTHON, "src/figures.py"],
}


def main():
    os.environ["PYTHONUTF8"] = "1"  # lietuviški užrašai ir Windows aplinkoje
    for name, command in STEPS.items():
        print(f"\n== {name}", flush=True)
        # check=True: jei žingsnis nepavyksta, toliau neinama.
        subprocess.run(command, cwd=PROJECT, check=True)
    print("\nViskas baigta. Paveikslai yra kataloge figures/.")


if __name__ == "__main__":
    main()
