"""
File Organizer - Automatizador de archivos
Organiza, limpia, elimina duplicados y renombra archivos desde un menú interactivo.
"""

import os
import shutil
import hashlib
import re
from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict


# ── Categorías por extensión ───────────────────────────────────────
CATEGORIES = {
    "Imágenes":    [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff"],
    "Vídeos":      [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".m4v"],
    "Audio":       [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a"],
    "Documentos":  [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".odt"],
    "Código":      [".py", ".js", ".html", ".css", ".java", ".c", ".cpp", ".ts", ".json", ".xml"],
    "Comprimidos": [".zip", ".rar", ".tar", ".gz", ".7z", ".bz2"],
    "Ejecutables": [".exe", ".msi", ".sh", ".bat", ".deb", ".dmg"],
}


# ── Utilidades de consola ──────────────────────────────────────────
def clear():
    os.system("cls" if os.name == "nt" else "clear")


def color(text, code):
    """Aplica color ANSI al texto."""
    return f"\033[{code}m{text}\033[0m"


def titulo(text):
    print(color(f"\n{'═' * 55}", "34"))
    print(color(f"  {text}", "1;34"))
    print(color(f"{'═' * 55}", "34"))


def ok(text):
    print(color(f"  ✔  {text}", "32"))


def warn(text):
    print(color(f"  ⚠  {text}", "33"))


def err(text):
    print(color(f"  ✖  {text}", "31"))


def info(text):
    print(color(f"  ·  {text}", "36"))


def pedir_ruta(mensaje="Introduce la ruta de la carpeta: "):
    """Solicita una ruta válida al usuario."""
    while True:
        ruta = input(color(f"\n  {mensaje}", "1")).strip().strip('"').strip("'")
        path = Path(ruta).expanduser().resolve()
        if path.is_dir():
            return path
        err(f"La ruta '{ruta}' no existe o no es una carpeta. Inténtalo de nuevo.")


def confirmar(pregunta):
    """Pide confirmación al usuario (s/n)."""
    respuesta = input(color(f"\n  {pregunta} [s/n]: ", "33")).strip().lower()
    return respuesta in ("s", "si", "sí", "y", "yes")


# ── 1. Organizar por extensión ─────────────────────────────────────
def organizar_por_extension():
    titulo("ORGANIZAR ARCHIVOS POR EXTENSIÓN")

    ruta = pedir_ruta()
    archivos = [f for f in ruta.iterdir() if f.is_file()]

    if not archivos:
        warn("No hay archivos en la carpeta seleccionada.")
        return

    # Vista previa
    preview = defaultdict(list)
    sin_categoria = []
    for archivo in archivos:
        ext = archivo.suffix.lower()
        categoria = next((c for c, exts in CATEGORIES.items() if ext in exts), None)
        if categoria:
            preview[categoria].append(archivo.name)
        else:
            sin_categoria.append(archivo.name)

    print(color("\n  Vista previa de la organización:", "1"))
    for cat, nombres in preview.items():
        info(f"{cat}: {len(nombres)} archivo(s)")
    if sin_categoria:
        info(f"Otros: {len(sin_categoria)} archivo(s) sin categoría conocida")

    if not confirmar("¿Proceder con la organización?"):
        warn("Operación cancelada.")
        return

    movidos = 0
    errores = 0
    for archivo in archivos:
        ext = archivo.suffix.lower()
        categoria = next((c for c, exts in CATEGORIES.items() if ext in exts), "Otros")
        destino = ruta / categoria
        destino.mkdir(exist_ok=True)
        try:
            shutil.move(str(archivo), destino / archivo.name)
            movidos += 1
        except Exception as e:
            err(f"No se pudo mover '{archivo.name}': {e}")
            errores += 1

    print()
    ok(f"Organización completada: {movidos} archivo(s) movido(s).")
    if errores:
        warn(f"{errores} archivo(s) no pudieron moverse.")


# ── 2. Eliminar duplicados ─────────────────────────────────────────
def calcular_hash(path, bloque=65536):
    """Calcula el hash MD5 de un archivo."""
    h = hashlib.md5()
    with open(path, "rb") as f:
        while chunk := f.read(bloque):
            h.update(chunk)
    return h.hexdigest()


def eliminar_duplicados():
    titulo("ELIMINAR ARCHIVOS DUPLICADOS")

    ruta = pedir_ruta()
    recursivo = confirmar("¿Buscar también en subcarpetas?")

    patron = ruta.rglob("*") if recursivo else ruta.glob("*")
    archivos = [f for f in patron if f.is_file()]

    if not archivos:
        warn("No hay archivos en la carpeta seleccionada.")
        return

    info(f"Analizando {len(archivos)} archivo(s)... (puede tardar un momento)")

    hashes = defaultdict(list)
    for archivo in archivos:
        try:
            h = calcular_hash(archivo)
            hashes[h].append(archivo)
        except Exception:
            pass

    duplicados = {h: paths for h, paths in hashes.items() if len(paths) > 1}

    if not duplicados:
        ok("No se encontraron archivos duplicados.")
        return

    total_duplicados = sum(len(v) - 1 for v in duplicados.values())
    print(color(f"\n  Se encontraron {len(duplicados)} grupo(s) con duplicados "
                f"({total_duplicados} archivo(s) a eliminar):", "1"))

    for i, (_, paths) in enumerate(duplicados.items(), 1):
        print(color(f"\n  Grupo {i}:", "33"))
        info(f"✔ Se conserva: {paths[0].name}  ({paths[0].parent})")
        for dup in paths[1:]:
            info(f"✖ Duplicado:  {dup.name}  ({dup.parent})")

    if not confirmar(f"¿Eliminar los {total_duplicados} duplicado(s)?"):
        warn("Operación cancelada.")
        return

    eliminados = 0
    for paths in duplicados.values():
        for dup in paths[1:]:
            try:
                dup.unlink()
                eliminados += 1
            except Exception as e:
                err(f"No se pudo eliminar '{dup.name}': {e}")

    print()
    ok(f"Eliminados {eliminados} archivo(s) duplicado(s).")


# ── 3. Limpiar archivos vacíos y antiguos ─────────────────────────
def limpiar_archivos():
    titulo("LIMPIAR ARCHIVOS VACÍOS Y ANTIGUOS")

    ruta = pedir_ruta()

    print(color("\n  ¿Qué quieres limpiar?", "1"))
    print("  [1] Solo archivos vacíos (0 bytes)")
    print("  [2] Solo archivos antiguos (por fecha)")
    print("  [3] Ambos")
    print("  [0] Cancelar")

    opcion = input(color("\n  Elige una opción: ", "1")).strip()
    if opcion not in ("1", "2", "3"):
        warn("Operación cancelada.")
        return

    dias = None
    if opcion in ("2", "3"):
        while True:
            try:
                dias = int(input(color("  Eliminar archivos no modificados en los últimos N días: ", "1")))
                if dias > 0:
                    break
                warn("Introduce un número mayor que 0.")
            except ValueError:
                warn("Introduce un número válido.")

    recursivo = confirmar("¿Buscar también en subcarpetas?")
    patron = ruta.rglob("*") if recursivo else ruta.glob("*")
    archivos = [f for f in patron if f.is_file()]

    a_eliminar = []
    ahora = datetime.now(timezone.utc).timestamp()

    for archivo in archivos:
        try:
            stat = archivo.stat()
            es_vacio = stat.st_size == 0
            es_antiguo = dias and (ahora - stat.st_mtime) > (dias * 86400)

            if opcion == "1" and es_vacio:
                a_eliminar.append((archivo, "vacío"))
            elif opcion == "2" and es_antiguo:
                a_eliminar.append((archivo, f"sin modificar > {dias} días"))
            elif opcion == "3" and (es_vacio or es_antiguo):
                razon = "vacío" if es_vacio else f"sin modificar > {dias} días"
                a_eliminar.append((archivo, razon))
        except Exception:
            pass

    if not a_eliminar:
        ok("No se encontraron archivos que cumplan los criterios.")
        return

    print(color(f"\n  Archivos a eliminar ({len(a_eliminar)}):", "1"))
    for archivo, razon in a_eliminar[:20]:
        info(f"{archivo.name}  —  {razon}")
    if len(a_eliminar) > 20:
        info(f"... y {len(a_eliminar) - 20} más.")

    if not confirmar(f"¿Eliminar estos {len(a_eliminar)} archivo(s)?"):
        warn("Operación cancelada.")
        return

    eliminados = 0
    for archivo, _ in a_eliminar:
        try:
            archivo.unlink()
            eliminados += 1
        except Exception as e:
            err(f"No se pudo eliminar '{archivo.name}': {e}")

    print()
    ok(f"Eliminados {eliminados} archivo(s).")


# ── 4. Renombrar archivos en lote ──────────────────────────────────
def renombrar_en_lote():
    titulo("RENOMBRAR ARCHIVOS EN LOTE")

    ruta = pedir_ruta()

    print(color("\n  ¿Cómo quieres renombrar?", "1"))
    print("  [1] Añadir prefijo a todos los archivos")
    print("  [2] Añadir sufijo (antes de la extensión)")
    print("  [3] Reemplazar texto en el nombre")
    print("  [4] Numeración secuencial  (ej: foto_001.jpg, foto_002.jpg...)")
    print("  [0] Cancelar")

    opcion = input(color("\n  Elige una opción: ", "1")).strip()
    if opcion not in ("1", "2", "3", "4"):
        warn("Operación cancelada.")
        return

    # Filtrar por extensión (opcional)
    ext_filtro = input(color("  Filtrar por extensión (ej: .jpg) o Enter para todos: ", "1")).strip().lower()
    archivos = sorted([
        f for f in ruta.iterdir()
        if f.is_file() and (not ext_filtro or f.suffix.lower() == ext_filtro)
    ])

    if not archivos:
        warn("No hay archivos que coincidan con el filtro.")
        return

    renombres = []

    if opcion == "1":
        prefijo = input(color("  Introduce el prefijo: ", "1")).strip()
        for f in archivos:
            renombres.append((f, f.parent / f"{prefijo}{f.name}"))

    elif opcion == "2":
        sufijo = input(color("  Introduce el sufijo: ", "1")).strip()
        for f in archivos:
            renombres.append((f, f.parent / f"{f.stem}{sufijo}{f.suffix}"))

    elif opcion == "3":
        buscar = input(color("  Texto a buscar: ", "1")).strip()
        reemplazar = input(color("  Reemplazar por: ", "1")).strip()
        for f in archivos:
            nuevo = f.name.replace(buscar, reemplazar)
            renombres.append((f, f.parent / nuevo))

    elif opcion == "4":
        base = input(color("  Nombre base (ej: foto): ", "1")).strip()
        inicio = input(color("  Empezar desde el número (Enter = 1): ", "1")).strip()
        inicio = int(inicio) if inicio.isdigit() else 1
        digitos = len(str(inicio + len(archivos)))
        for i, f in enumerate(archivos, inicio):
            nuevo = f"{base}_{str(i).zfill(digitos)}{f.suffix}"
            renombres.append((f, f.parent / nuevo))

    # Vista previa
    print(color("\n  Vista previa (primeros 10):", "1"))
    for orig, nuevo in renombres[:10]:
        info(f"{orig.name}  →  {nuevo.name}")
    if len(renombres) > 10:
        info(f"... y {len(renombres) - 10} más.")

    if not confirmar(f"¿Renombrar estos {len(renombres)} archivo(s)?"):
        warn("Operación cancelada.")
        return

    renombrados = 0
    for orig, nuevo in renombres:
        try:
            if nuevo.exists():
                warn(f"'{nuevo.name}' ya existe, se omite.")
                continue
            orig.rename(nuevo)
            renombrados += 1
        except Exception as e:
            err(f"No se pudo renombrar '{orig.name}': {e}")

    print()
    ok(f"Renombrados {renombrados} archivo(s).")


# ── Menú principal ─────────────────────────────────────────────────
def menu():
    while True:
        clear()
        print(color("""
  ╔═══════════════════════════════════════════════════╗
  ║          🗂️  FILE ORGANIZER  v1.0                 ║
  ║       Automatizador de archivos en Python         ║
  ╚═══════════════════════════════════════════════════╝
        """, "1;34"))

        print(color("  ¿Qué quieres hacer?\n", "1"))
        print("  [1]  📁  Organizar archivos por extensión")
        print("  [2]  🔍  Eliminar archivos duplicados")
        print("  [3]  🧹  Limpiar archivos vacíos y antiguos")
        print("  [4]  ✏️   Renombrar archivos en lote")
        print(color("\n  [0]  Salir", "31"))

        opcion = input(color("\n  Elige una opción: ", "1;36")).strip()

        if opcion == "1":
            organizar_por_extension()
        elif opcion == "2":
            eliminar_duplicados()
        elif opcion == "3":
            limpiar_archivos()
        elif opcion == "4":
            renombrar_en_lote()
        elif opcion == "0":
            print(color("\n  ¡Hasta luego! 👋\n", "32"))
            break
        else:
            warn("Opción no válida. Elige entre 0 y 4.")

        input(color("\n  Pulsa Enter para volver al menú...", "2"))


if __name__ == "__main__":
    menu()
