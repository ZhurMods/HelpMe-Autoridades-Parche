"""Aplica el parche "HelpMe + Autoridades" (1.1.0 -> 1.2.1) sobre el helpme.luau
original de keiranross. No trae el mod original: solo cambia tu copia.

Uso: python aplicar.py [carpeta]   (por defecto, la carpeta de arriba de "parche")
"""
import hashlib
import os
import re
import shutil
import sys

ORIGINAL_SHA = "8e562e7de81e47b6ac47dd1fa0768c85614d3f25ffad3a190054e25c5bb9ebab"  # 1.1.0, fin de linea LF
PARCHEADO_SHA = "ba87425c81aaf5e5a7a947fb9698a487ef6acba8b81ccccb9b3934d126b1d0d8"  # 1.2.1
AQUI = os.path.dirname(os.path.abspath(__file__))
DIFF = os.path.join(AQUI, "helpme-1.1.0-a-1.2.1.diff")


def sha(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def leer(ruta: str) -> str:
    with open(ruta, "rb") as f:
        return f.read().decode("utf-8").replace("\r\n", "\n")


def aplicar_diff(texto: str, diff: str) -> str:
    viejas = texto.split("\n")
    nuevas: list[str] = []
    pos = 0
    lineas = diff.split("\n")
    i = 0
    while i < len(lineas):
        m = re.match(r"@@ -(\d+)(?:,(\d+))? \+\d+(?:,\d+)? @@", lineas[i])
        i += 1
        if not m:
            continue
        inicio = int(m.group(1)) - (0 if m.group(2) == "0" else 1)
        if inicio < pos:
            raise ValueError("diff desordenado")
        nuevas.extend(viejas[pos:inicio])
        pos = inicio
        while i < len(lineas) and not lineas[i].startswith("@@"):
            l = lineas[i]
            i += 1
            if l.startswith("\\"):
                continue
            if l == "" and i == len(lineas):
                break
            tipo, cuerpo = l[:1], l[1:]
            if tipo in (" ", "-"):
                if pos >= len(viejas) or viejas[pos] != cuerpo:
                    raise ValueError(f"no coincide la linea {pos + 1}")
                pos += 1
                if tipo == " ":
                    nuevas.append(cuerpo)
            elif tipo == "+":
                nuevas.append(cuerpo)
    nuevas.extend(viejas[pos:])
    return "\n".join(nuevas)


def buscar(raiz: str) -> list[str]:
    halladas = []
    for d, carpetas, archivos in os.walk(raiz):
        carpetas[:] = [c for c in carpetas if c.lower() not in ("parche", "node_modules", ".git")]
        if "helpme.luau" in archivos:
            halladas.append(os.path.join(d, "helpme.luau"))
    return halladas


def main() -> int:
    raiz = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, ".."))
    halladas = buscar(raiz)
    if not halladas:
        print(f"[ERROR] No encontre helpme.luau dentro de: {raiz}")
        print("        Copia este parche en la carpeta donde esta helpme.luau (vodka-win64\\scripts).")
        return 1
    with open(DIFF, "rb") as f:
        diff = f.read().decode("utf-8").replace("\r\n", "\n")
    errores = 0
    for ruta in halladas:
        texto = leer(ruta)
        actual = sha(texto)
        if actual == PARCHEADO_SHA:
            print(f"[OK] Ya estaba parcheado: {ruta}")
            continue
        if actual != ORIGINAL_SHA:
            print(f"[AVISO] {ruta} no es el HelpMe 1.1.0 original (otra version o ya modificado). No lo toco.")
            errores += 1
            continue
        nuevo = aplicar_diff(texto, diff)
        if sha(nuevo) != PARCHEADO_SHA:
            print(f"[ERROR] El resultado no es el esperado. No toco {ruta}.")
            errores += 1
            continue
        respaldo = ruta + ".original"
        if not os.path.exists(respaldo):
            shutil.copy2(ruta, respaldo)
        tmp = ruta + ".nuevo"
        with open(tmp, "wb") as f:
            f.write(nuevo.encode("utf-8"))
        os.replace(tmp, ruta)
        print(f"[OK] HelpMe 1.2.1 aplicado: {ruta}")
        print(f"     Copia del original: {respaldo}")
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
