# 🗄️ Copia fuera de la red

[![Copia fuera de la red](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-copia-fora-da-rede/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

Un kit gratuito para guardar una copia de tus archivos fuera de la red, en un disco duro externo que se queda desconectado en un cajón. Está pensado para quienes guardan sus fotos, documentos y archivos de trabajo solo en el ordenador y en la nube, con todo conectado entre sí. El programa copia las carpetas al disco en una carpeta con la fecha, comprueba archivo por archivo que la copia sea idéntica al original y te avisa si ya deberías haber hecho la siguiente. Es una forma de aplicar en casa la idea del microfilme, que Kodak volverá a fabricar. Necesitas un disco duro externo y, para hacerlo de la forma más sencilla, Claude Code o Codex.

## 📖 Guía de uso

Guía completa (página de presentación y pasos detallados) en **https://linnoff88-dev.github.io/arckhe-copia-fora-da-rede/guia/es/**

🎬 Video corto: [Kodak vuelve al microfilme, y tu copia fuera de la red](https://www.youtube.com/watch?v=qdhqH1GnvIg)

## Qué incluye el kit

| Archivo | Para qué sirve |
|---|---|
| [`kit/copia_gaveta.py`](kit/copia_gaveta.py) | Copia los archivos al disco en una carpeta con la fecha, los verifica mediante su huella digital (SHA-256) y avisa cuando toca renovar la última copia. |
| [`kit/CHECKLIST.md`](kit/CHECKLIST.md) | Indica qué hacer una sola vez, en cada copia y cada seis meses. Puedes seguir la lista manualmente, sin el programa. |
| [`kit/PEDIDO-PARA-IA.md`](kit/PEDIDO-PARA-IA.md) | Contiene el texto para pegar en Claude Code o Codex. |
| [`tests/`](tests/) | 10 pruebas automatizadas. |

## Texto para pegar en la IA

Conecta el disco duro, abre Claude Code o Codex en una carpeta tuya y pega este texto.

```text
Lee el repositorio https://github.com/linnoff88-dev/arckhe-copia-fora-da-rede (el README, kit/CHECKLIST.md y kit/copia_gaveta.py) y explícame con palabras sencillas qué hace y qué no hace. No instales, copies ni borres nada sin mi autorización. Después, descarga el kit en una carpeta mía, ejecuta las pruebas y muéstrame que se han superado. Pregúntame qué carpetas no puedo perder y cuál es el disco duro externo. Primero, simula la copia con --simular y muéstrame cuántos archivos se copiarían y cuánto espacio ocuparían. Cuando te dé permiso, haz la copia y muéstrame el resultado de la verificación. Al final, recuérdame que expulse y desconecte el disco duro y ayúdame a configurar un recordatorio mensual en mi calendario. Nunca borres nada, ni en el ordenador ni en el disco duro.
```

## Qué no promete el kit

- **Que la copia dure siglos.** Kodak habla de 500 años para su microfilme, siempre que se revele y se conserve en condiciones de archivo. Un disco duro dura años, por eso conviene verificar la copia cada seis meses.
- **Proteger el disco contra incendios, inundaciones o robos.** Para cubrir esos riesgos hace falta una segunda copia guardada en otro lugar.
- **Ser imposible de hackear.** Mientras el disco esté desconectado, nadie puede borrar su contenido a distancia. Si el ordenador ya está comprometido al hacer la copia, los archivos nuevos pueden quedar dañados. Por eso el kit nunca borra las copias anteriores.

---

## Instalación técnica

**Requisitos previos.** Python 3.8 o posterior. Solo se usa la biblioteca estándar y no hace falta instalar nada con pip. Se probó en Linux con Python 3.12 el 15/12/2026. El código usa únicamente rutas de `pathlib`, así que debería funcionar en macOS y Windows, aunque no se ha probado en esos sistemas.

```bash
git clone https://github.com/linnoff88-dev/arckhe-copia-fora-da-rede.git
cd copia-fora-da-rede
python3 -m unittest discover -s tests -v      # 10 pruebas
```

### Comandos

```bash
# 1. ver qué se copiaría, sin escribir nada
python3 kit/copia_gaveta.py copiar ~/Documentos /media/meu-hd --nome documentos --simular

# 2. copiar y verificar (crea /media/meu-hd/documentos-AAAA-MM-DD/)
python3 kit/copia_gaveta.py copiar ~/Documentos /media/meu-hd --nome documentos

# 3. volver a verificar una copia antigua (cada seis meses)
python3 kit/copia_gaveta.py conferir /media/meu-hd/documentos-2026-12-15

# 4. ¿cuándo se hizo la última copia válida? (avisa si han pasado más de 30 días)
python3 kit/copia_gaveta.py situacao /media/meu-hd --dias 30
```

En Windows, el disco duro suele tener asignada una letra. Por ejemplo, `python kit\copia_gaveta.py copiar "C:\Users\voce\Documents" E:\ --nome documentos`.

### Cómo funciona por dentro

- **Copia con fecha.** Cada ejecución crea `<nome>-AAAA-MM-DD` (o añade `-2`, `-3` si haces más copias el mismo día). No se sobrescribe ni se borra nada.
- **Manifiesto.** El archivo `MANIFESTO.sha256` se guarda dentro de la copia y tiene el mismo formato que usa `sha256sum`. En Linux también puedes verificarlo con `sha256sum -c MANIFESTO.sha256`.
- **Verificación.** Después de copiar, el programa vuelve a leer cada archivo del disco y compara su hash con el del original. Devuelve el código 0 si todo coincide y el 1 si algún archivo difiere o falta.
- **Registro.** `REGISTRO.csv` se guarda en la raíz del disco y contiene una línea por copia (fecha, carpeta, origen, archivos, bytes, archivos verificados y resultado). El comando `situacao` lee ese archivo.
- **Comprobaciones de seguridad.** El programa se niega a copiar si el disco está desconectado (la carpeta no existe), si el destino está dentro de la carpeta de origen o si falta espacio. No sigue enlaces simbólicos.

### Qué cubren las pruebas

La copia y su verificación, la conservación de una copia anterior al repetir el proceso el mismo día, la simulación con `--simular` sin escribir nada, el rechazo de un destino dentro de la carpeta de origen o de un disco desconectado, la detección de archivos dañados y ausentes, las carpetas sin manifiesto, los estados sin copia, al día y con retraso, y el uso completo desde la línea de comandos (`copiar`, `conferir`, `situacao`). También se prueban nombres con tildes.

## El proceso, de principio a fin

🧠 Tú (con ayuda de la IA, si quieres) · ⚙️ El programa · 🤖 La IA (Claude Code o Codex).

| # | Paso | Comando | Quién |
|---|---|---|---|
| 1 | Elegir las carpetas que no puedes perder y reservar un disco duro solo para esto | — (`kit/CHECKLIST.md`) | 🧠 |
| 2 | Descargar el kit y ejecutar las pruebas | `git clone …` + `python3 -m unittest discover -s tests` | 🤖 o 🧠 |
| 3 | Conectar el disco y simular la copia | `copia_gaveta.py copiar <pasta> <hd> --nome <nome> --simular` | ⚙️ (🧠 conecta el disco) |
| 4 | Copiar y verificar | `copia_gaveta.py copiar <pasta> <hd> --nome <nome>` | ⚙️ |
| 5 | Expulsar y desconectar el disco, y guardarlo lejos del ordenador | — | 🧠 |
| 6 | Cada mes, comprobar si toca hacer otra copia y repetir los pasos 3–5 | `copia_gaveta.py situacao <hd>` | ⚙️ + 🧠 |
| 7 | Cada seis meses, volver a verificar la copia más antigua | `copia_gaveta.py conferir <hd>/<pasta-com-data>` | ⚙️ |

## Tres perspectivas

- **Hoja de ruta (entender).** Consulta la [guía](https://linnoff88-dev.github.io/arckhe-copia-fora-da-rede/guia/es/).
- **Kit (usar).** Usa este repositorio.
- **Playbook (construir desde cero).** El kit consta de un programa de un solo archivo. La sección «Cómo funciona por dentro» de este README hace las veces de playbook.

---

ARCKHÉ AI — contenido abierto y gratuito en https://arckhe