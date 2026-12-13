"""Arma el video final: ajusta cada escena a su audio, renderiza y une.

Uso (desde la carpeta Video, con el entorno .venv):
    python montar.py            # todas las escenas
    python montar.py 03 11      # solo esas escenas, y vuelve a unir

Necesita: escenas.txt, audio/NN.m4a, ffmpeg y LaTeX (TinyTeX) en el PATH.
Paso 1: mide cuanto duran animaciones y pausas de la escena (render en seco).
Paso 2: calcula los factores para que la escena dure lo mismo que el audio:
        las animaciones se alargan como maximo 1.5 veces y el resto del
        tiempo se reparte en las pausas.
Paso 3: renderiza en 1080p y le pone el audio. Paso 4: une todo.
"""
import json
import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
MANIM = os.path.join(AQUI, ".venv", "Scripts", "manim")
SALIDA = os.path.join(AQUI, "salida")
ENTRADA, COLA = 0.4, 0.8          # silencio antes y despues de la voz [s]
MAX_FP = 1.5


def duracion(ruta):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", ruta], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def manim(archivo, clase, extra, fp=1.0, fw=1.0):
    env = dict(os.environ, VIDEO_FP=repr(fp), VIDEO_FW=repr(fw))
    r = subprocess.run([MANIM, "--disable_caching", *extra, archivo + ".py", clase],
                       cwd=AQUI, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"Fallo el render de {clase}:\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")


def hacer(num, archivo, clase):
    audio = os.path.join(AQUI, "audio", num + ".m4a")
    objetivo = ENTRADA + duracion(audio) + COLA
    manim(archivo, clase, ["-ql", "--dry_run"])
    with open(os.path.join(AQUI, "media", "tiempos", clase + ".json")) as fh:
        t = json.load(fh)
    p, w = t["play"], t["wait"]
    fp = min(MAX_FP, objetivo / (p + w))
    fw = (objetivo - fp * p) / w
    manim(archivo, clase, ["-r", "1920,1080", "--fps", "30"], fp, fw)
    video = os.path.join(AQUI, "media", "videos", archivo, "1080p30", clase + ".mp4")
    dv = duracion(video)
    if dv < objetivo - 0.2:          # quedo corta (redondeo a fotogramas): alargar las pausas
        fw += (objetivo - dv) / w
        manim(archivo, clase, ["-r", "1920,1080", "--fps", "30"], fp, fw)
        dv = duracion(video)
    destino = os.path.join(SALIDA, num + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", audio,
                    "-filter_complex",
                    f"[1:a]loudnorm=I=-16:TP=-1.5:LRA=11,adelay={int(ENTRADA * 1000)}:all=1,apad[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-ac", "2", "-t", f"{dv:.3f}", destino], check=True)
    print(f"{num} {clase}: audio {duracion(audio):.1f} s, video {dv:.1f} s, "
          f"fp {fp:.2f}, fw {fw:.2f}", flush=True)


def grabacion_de_pantalla(num, origen):
    """Convierte una grabacion de pantalla al mismo formato de las escenas."""
    destino = os.path.join(SALIDA, num + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", origen,
                    "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,"
                           "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p",
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-c:v", "libx264", "-profile:v", "high", "-crf", "20", "-video_track_timescale", "15360",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", destino], check=True)
    print(f"{num} grabacion de pantalla: {duracion(destino):.1f} s", flush=True)


def main():
    os.makedirs(SALIDA, exist_ok=True)
    with open(os.path.join(AQUI, "escenas.txt")) as fh:
        escenas = [l.split() for l in fh if l.strip()]
    pedir = sys.argv[1:]
    con_audio = []
    for num, archivo, clase in escenas:
        grabacion = os.path.join(AQUI, "audio", num + ".mp4")
        if archivo == "-":                      # grabacion de pantalla con voz
            if os.path.exists(grabacion):
                con_audio.append(num)
                if not pedir or num in pedir:
                    grabacion_de_pantalla(num, grabacion)
            continue
        if not os.path.exists(os.path.join(AQUI, "audio", num + ".m4a")):
            print(f"{num} {clase}: sin audio, se omite", flush=True)
            continue
        con_audio.append(num)
        if not pedir or num in pedir:
            hacer(num, archivo, clase)
    lista = os.path.join(SALIDA, "lista.txt")
    with open(lista, "w") as fh:
        fh.writelines(f"file '{num}.mp4'\n" for num in con_audio)
    final = os.path.join(SALIDA, "video_final.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista,
                    "-c", "copy", "-movflags", "+faststart", final], check=True)
    print(f"Listo: {final} ({duracion(final) / 60:.2f} min)", flush=True)
    musica = os.path.join(AQUI, "audio", "musica.m4a")
    if os.path.exists(musica):
        mezclar_musica(final, musica)


VOLUMEN_MUSICA = 0.06             # respecto a la voz (1.0); muy baja, de fondo


def mezclar_musica(final, musica):
    """Pone la musica de fondo, en bucle, baja y con entrada y salida graduales."""
    d = duracion(final)
    con_musica = os.path.join(SALIDA, "video_final_musica.mp4")
    filtro = (f"[1:a]loudnorm=I=-16:TP=-1.5:LRA=11,volume={VOLUMEN_MUSICA},"
              f"afade=t=in:d=2,afade=t=out:st={d - 4:.2f}:d=4[m];"
              f"[0:a][m]amix=inputs=2:duration=first:normalize=0[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", final, "-stream_loop", "-1", "-i", musica,
                    "-filter_complex", filtro, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{d:.3f}",
                    "-movflags", "+faststart", con_musica], check=True)
    print(f"Con musica: {con_musica}", flush=True)


if __name__ == "__main__":
    main()
