# FILE ORGANIZER v.1.0

Automatizador de archivos en Python con menú interactivo en consola.

## ¿Qué hace?

- **Organizar por extensión** — mueve tus archivos a carpetas por categoría (Imágenes, Vídeos, Documentos, Código...)
- **Eliminar duplicados** — detecta archivos idénticos por contenido (hash MD5) y elimina las copias
- **Limpiar archivos** — elimina archivos vacíos (0 bytes) o sin modificar en N días
- **Renombrar en lote** — añade prefijos, sufijos, reemplaza texto o numera secuencialmente

## Requisitos

- Python 3.10 o superior
- No requiere librerías externas (solo módulos de la librería estándar)

## Uso

```bash
python organizer.py
```

Se abrirá un menú interactivo en la consola donde podrás elegir la operación y la carpeta a procesar.

## Ejemplo de uso

```
╔═══════════════════════════════════════════════════╗
║              FILE ORGANIZER  v1.0                 ║
║       Automatizador de archivos en Python         ║
╚═══════════════════════════════════════════════════╝

  ¿Qué quieres hacer?

  [1]  📁  Organizar archivos por extensión
  [2]  🔍  Eliminar archivos duplicados
  [3]  🧹  Limpiar archivos vacíos y antiguos
  [4]  ✏️   Renombrar archivos en lote

  [0]  Salir
```

## Estructura del proyecto

```
file_organizer/
│
├── organizer.py     # Script principal
└── README.md        # Este archivo
```

## Módulos de Python utilizados

| Módulo | Para qué se usa |
|--------|----------------|
| `os` | Detectar sistema operativo, limpiar consola |
| `shutil` | Mover archivos entre carpetas |
| `hashlib` | Calcular hash MD5 para detectar duplicados |
| `pathlib` | Manejar rutas de forma moderna y multiplataforma |
| `datetime` | Calcular antigüedad de los archivos |
| `collections` | `defaultdict` para agrupar archivos por categoría |

## Categorías de organización

| Carpeta | Extensiones |
|---------|------------|
| Imágenes | `.jpg` `.jpeg` `.png` `.gif` `.bmp` `.svg` `.webp` |
| Vídeos | `.mp4` `.avi` `.mkv` `.mov` `.wmv` `.flv` |
| Audio | `.mp3` `.wav` `.flac` `.aac` `.ogg` |
| Documentos | `.pdf` `.doc` `.docx` `.xls` `.xlsx` `.txt` |
| Código | `.py` `.js` `.html` `.css` `.java` `.json` |
| Comprimidos | `.zip` `.rar` `.tar` `.gz` `.7z` |
| Ejecutables | `.exe` `.sh` `.bat` `.deb` |

## Autor

Desarrollado como proyecto de práctica (Python + GitHub)
por Roberto Jiménez Parra
