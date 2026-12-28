"""Crea i post finti della simulazione: slide e video disegnati, didascalie e parlato inventati.

    python3 simulazione/crea_post.py      (richiede cairosvg e ffmpeg)
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import cairosvg

QUI = Path(__file__).parent / "post"
L, A = 720, 900
FONT = "font-family='Inter,Helvetica,Arial,sans-serif'"


def slide(fondo: str, forme: str, righe: list[str], inchiostro: str = "#fff", corpo: int = 58) -> str:
    y = A - 60 - (len(righe) - 1) * int(corpo * 1.12)
    testo = "".join(f"<text x='48' y='{y + i * int(corpo * 1.12)}' font-size='{corpo}' font-weight='700' "
                    f"fill='{inchiostro}' {FONT}>{r}</text>" for i, r in enumerate(righe))
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{L}' height='{A}'>"
            f"<rect width='{L}' height='{A}' fill='{fondo}'/>{forme}{testo}</svg>")


PIATTO = ("<circle cx='360' cy='360' r='270' fill='#fff6e4'/><circle cx='360' cy='360' r='205' fill='#f0b429'/>"
          "<circle cx='290' cy='300' r='44' fill='#fbe3a2'/><circle cx='420' cy='330' r='52' fill='#fbe3a2'/>"
          "<circle cx='345' cy='435' r='48' fill='#fbe3a2'/><circle cx='450' cy='440' r='26' fill='#b8431f'/>"
          "<circle cx='250' cy='400' r='22' fill='#b8431f'/>")
LIBRI = "".join(f"<rect x='{70 + i * 98}' y='{170 + (i * 47) % 110}' width='84' height='{480 - (i * 47) % 110}' fill='{c}'/>"
                for i, c in enumerate(["#f4efe6", "#e4572e", "#f4efe6", "#f2b134", "#0f3d3e", "#f4efe6"]))
FILM = ("<circle cx='500' cy='250' r='120' fill='#ffd9a0'/><rect y='560' width='720' height='340' fill='#0d2027'/>"
        "<rect x='90' y='330' width='150' height='240' fill='#0d2027'/><rect x='270' y='430' width='190' height='140' fill='#0d2027'/>"
        "<rect x='500' y='390' width='120' height='180' fill='#0d2027'/>")
DISCO = "<circle cx='360' cy='350' r='290' fill='#101418'/>" + "".join(
    f"<circle cx='360' cy='350' r='{r}' fill='none' stroke='#39424c' stroke-width='3'/>" for r in range(130, 290, 26)
) + "<circle cx='360' cy='350' r='98' fill='#f26b3a'/><circle cx='360' cy='350' r='12' fill='#1f5fa8'/>"
GRIGLIA = "".join(f"<rect x='{48 + c * 212}' y='{60 + r * 168}' width='200' height='156' fill='{'#111' if (r * 3 + c) in (1, 3, 8) else '#fff'}'/>"
                  for r in range(4) for c in range(3))
COPERTINA = ("<rect x='170' y='70' width='380' height='560' fill='#fff'/><circle cx='360' cy='300' r='120' fill='#e63946'/>"
             "<rect x='210' y='470' width='300' height='22' fill='#111'/><rect x='210' y='510' width='190' height='22' fill='#111'/>")

POST: list[dict[str, Any]] = [
    dict(id="SIMricetta1", autore="cucina.di.prova", video=True,
         slide=[slide("#c8371b", PIATTO, ["Pasta, patate", "e provola"]),
                slide("#c8371b", PIATTO, ["320 g pasta mista", "500 g patate", "200 g provola"], corpo=48),
                slide("#7d1f10", PIATTO, ["Riposo: 5 minuti", "prima di servire"], corpo=48)],
         didascalia="Pasta, patate e provola come si fa a Napoli 🍝\n\nSalvala per il weekend!\n\n#ricette #cucinanapoletana",
         parlato="Oggi facciamo pasta, patate e provola. Soffriggi sedano, carota e cipolla, aggiungi le patate a cubetti "
                 "e copri di acqua calda. Dopo venti minuti butta la pasta mista direttamente in pentola. A fuoco spento "
                 "unisci la provola a dadini e il parmigiano, poi lascia riposare cinque minuti: deve essere azzeccata."),
    dict(id="SIMlibri001", autore="scaffale.di.prova",
         slide=[slide("#1d6f6a", LIBRI, ["Tre romanzi", "da leggere in inverno"], corpo=50),
                slide("#1d6f6a", LIBRI, ["Se una notte d'inverno", "un viaggiatore", "Italo Calvino"], corpo=46),
                slide("#1d6f6a", LIBRI, ["Il nome della rosa", "Umberto Eco"], corpo=50),
                slide("#1d6f6a", LIBRI, ["Lessico famigliare", "Natalia Ginzburg"], corpo=50)],
         didascalia="Tre romanzi italiani per le serate d'inverno. Quale manca?\n\n#libri #letture"),
    dict(id="SIMfilm0001", autore="cineforum.di.prova", video=True,
         slide=[slide("#e2703a", FILM, ["Perfect Days"]), slide("#5b7f95", FILM, ["Regia di", "Wim Wenders"]),
                slide("#e2703a", FILM, ["Tokyo, 2023"])],
         didascalia="Il film che ti fa rallentare 🎬\n\n#cinema",
         parlato="Perfect Days di Wim Wenders racconta le giornate di Hirayama, che pulisce i bagni pubblici di Tokyo, "
                 "ascolta cassette e fotografa gli alberi. Non succede quasi nulla, ed è proprio questo il punto."),
    dict(id="SIMdisco001", autore="vinili.di.prova",
         slide=[slide("#1f5fa8", DISCO, ["Kind of Blue", "Miles Davis, 1959"], corpo=52),
                slide("#1f5fa8", DISCO, ["Da dove partire:", "So What"], corpo=52)],
         didascalia="Se vuoi iniziare con il jazz modale, parti da qui.\n\n#vinile #jazz"),
    dict(id="SIMgrafica1", autore="studio.di.prova",
         slide=[slide("#ffcf24", GRIGLIA, ["La griglia modulare"], "#111", 54),
                slide("#ffcf24", GRIGLIA, ["1. Margini", "2. Colonne", "3. Moduli"], "#111", 50)],
         didascalia="Come costruire una griglia modulare in 3 passi, sulla lezione di Josef Müller-Brockmann.\n\n#graphicdesign #grid"),
    dict(id="SIMcover001", autore="copertine.di.prova",
         slide=[slide("#bcd4e6", COPERTINA, ["Un cerchio, due barre.", "Una copertina."], "#111", 48)],
         didascalia="Perché questa copertina di un romanzo funziona: contrasto, un solo segno, molto bianco.\n\n#bookcover #coverdesign"),
    dict(id="SIMrimosso1", errore="ERROR: [Instagram] SIMrimosso1: Video unavailable"),
    dict(id="SIMriserva1", errore="ERROR: [Instagram] SIMriserva1: Instagram sent an empty media response. Check if this post is "
                                  "accessible in your browser without being logged-in."),
    dict(id="SIMguasto01", errore="ERROR: [Instagram] SIMguasto01: Unable to download webpage: The read operation timed out"),
]


def png(svg: str, dove: Path) -> None:
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(dove))


def ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def main() -> None:
    shutil.rmtree(QUI, ignore_errors=True)
    for post in POST:
        cartella = QUI / f"instagram-{post['id']}"
        cartella.mkdir(parents=True)
        link = f"https://www.instagram.com/p/{post['id']}/"
        dati: dict[str, Any] = {"link": link}
        if "errore" in post:
            dati["error"] = post["errore"]
        else:
            dati["info"] = {"id": post["id"], "webpage_url": link, "extractor_key": "Instagram",
                            "title": f"Post by {post['autore']}", "channel": post["autore"],
                            "uploader": post["autore"], "description": post["didascalia"]}
            with tempfile.TemporaryDirectory() as tmp:
                pagine = []
                for i, s in enumerate(post["slide"], start=1):
                    png(s, Path(tmp) / f"{i:02d}.png")
                    ffmpeg("-i", f"{tmp}/{i:02d}.png", "-q:v", "4", str(cartella / f"{i:02d}.jpg"))
                    pagine.append(f"{i:02d}.jpg")
                if post.get("video"):
                    ffmpeg("-framerate", "1/2", "-i", f"{tmp}/%02d.png", "-f", "lavfi", "-t", str(2 * len(pagine)),
                           "-i", "sine=frequency=220", "-r", "12", "-c:v", "libx264", "-crf", "30", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "24k", str(cartella / "media.mp4"))
                    for p in pagine[1:]:
                        (cartella / p).unlink()
                    (cartella / "01.jpg").rename(cartella / "thumbnail.jpg")
                    dati |= {"media": "media.mp4", "thumbnail": "thumbnail.jpg",
                             "speech": {"text": post["parlato"], "language": "it"}}
                else:
                    dati["info"]["_type"] = "playlist"
                    dati["images"] = pagine
        (cartella / "post.json").write_text(json.dumps(dati, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
