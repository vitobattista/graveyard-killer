"""Simulazione completa: dal post condiviso alla scheda archiviata, senza Instagram e senza Notion.

    python3 simulazione/simula.py [--uscita schede.json]

Veri: link.py, post.py (con ffmpeg) e vault.py. Finti: Instagram e la trascrizione, sostituiti da post_tools.py
con i post inventati in post/. La Libreria è una cartella Obsidian temporanea, al posto di Notion.
Titoli, categorie e riassunti vengono da giudizi.json: li ha scritti Claude guardando i fotogrammi, le didascalie
e il parlato che post.py aveva estratto. La simulazione quindi non rimette alla prova il giudizio di Claude.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

QUI = Path(__file__).parent
SCRIPTS = QUI.parent / "plugin/skills/graveyard-killer/scripts"
GIUDIZI: dict[str, Any] = json.loads((QUI / "giudizi.json").read_text(encoding="utf-8"))
RISERVATO = "Instagram mostra questo post solo a chi ha effettuato l'accesso"
IG = "https://www.instagram.com"

GIORNO_1 = [
    f"Pasta, patate e provola come si fa a Napoli\n{IG}/reel/SIMricetta1/?igsh=abc",
    f"{IG}/p/SIMlibri001/?igsh=abc&img_index=1",
    f"{IG}/reel/SIMfilm0001/?igsh=abc",
    f"{IG}/p/SIMdisco001/",
    f"{IG}/p/SIMgrafica1/?utm_source=ig_web_copy_link",
    f"{IG}/p/SIMcover001/",
    f"{IG}/p/SIMlibri001/?igsh=xyz",
    f"{IG}/stories/studio.di.prova/123456/",
    f"{IG}/p/SIMrimosso1/",
    f"{IG}/p/SIMriserva1/",
    f"{IG}/reel/SIMguasto01/",
]
GIORNO_2 = [f"{IG}/reel/SIMfilm0001/"]


class Simulazione:
    def __init__(self, base: Path) -> None:
        self.base = base
        self.libreria = base / "Vault/Graveyard Killer"
        self.schede, self.allegati = self.libreria / "Schede", self.libreria / "Allegati"
        self.arrivi, self.letti = self.libreria / "Condividi qui.md", self.libreria / "Già letti.md"
        finti = base / "bin"
        finti.mkdir()
        for nome in ("yt-dlp", "gallery-dl", "parakeet-mlx", "mlx_whisper", "whisper-ctranslate2"):
            shutil.copy(QUI / "post_tools.py", finti / nome)
            (finti / nome).chmod(0o755)
        (finti / "fakes.json").write_text(json.dumps(
            {"scripts": str(SCRIPTS), "fixtures": str(QUI / "post"), "log": str(base / "chiamate.jsonl")}))
        self.env = {**os.environ, "PATH": f"{finti}{os.pathsep}{os.environ['PATH']}", "GK_PAUSE_SCALE": "0.001",
                    "TMPDIR": str(base / "tmp")}
        (base / "tmp").mkdir()
        (base / "Vault/.obsidian").mkdir(parents=True)
        for cartella in (self.libreria, self.schede, self.allegati):
            self.script("vault.py", "new-folder", str(cartella))
        for nota in (self.arrivi, self.letti):
            self.script("vault.py", "new-file", str(nota))

    def script(self, nome: str, *args: str, stdin: str | None = None) -> Any:
        fatto = subprocess.run([sys.executable, str(SCRIPTS / nome), *args], input=stdin or "", text=True,
                               capture_output=True, env=self.env)
        if not fatto.stdout.strip():
            raise RuntimeError(fatto.stderr)
        righe = [json.loads(r) for r in fatto.stdout.splitlines()]
        if isinstance(righe[0], dict) and "error" in righe[0] and nome == "vault.py":
            raise RuntimeError(righe[0]["error"])
        return righe if "list" in args[:1] else righe[0]

    def scrivi(self, comando: list[str], dati: dict[str, Any]) -> Any:
        return self.script("vault.py", *comando, stdin=json.dumps(dati))

    def elenco(self, *dove: str) -> list[dict[str, Any]]:
        filtri = [x for d in dove for x in ("--where", d)]
        righe = self.script("vault.py", "list", str(self.schede), *filtri, "--extra", "path")[1:]
        return [{**r["properties"], "name": r["name"], "path": r["path"]} for r in righe]

    def condividi(self, testi: list[str]) -> None:
        """Quello che fa l'iPhone: aggiunge il testo condiviso in fondo agli arrivi."""
        with self.arrivi.open("a", encoding="utf-8") as f:
            f.write("".join(t + "\n" for t in testi))

    def adotta(self, oggi: str) -> int:
        condivisi = self.script("vault.py", "shares", str(self.arrivi), str(self.letti))["shares"]
        for c in condivisi:
            post = self.script("link.py", stdin=c["link"] or c["text"])
            storia = post.get("unsupported") == "story"
            link = c["link"] if storia else post["link"]
            campi: dict[str, Any] = {
                "Titolo": "Storia Instagram" if storia else "⏳ Post Instagram", "Link": link, "Piattaforma": "Instagram",
                "Categoria": "Altro", "Stato": "Non disponibile" if storia else "Da leggere",
                "Catturato il": {"date": oggi}}
            if storia:
                campi |= {"Nota": "Le Storie non si possono conservare", "Elaborato il": {"date": oggi}}
            prima = [] if storia else self.elenco(f"Link={link}")
            if prima:
                self.scrivi(["update", prima[0]["path"]], {"append": [{"markdown": f"Salvato di nuovo il {oggi}"}]})
                campi["Nota"] = f"Duplicato di {prima[0]['name']}"
            self.scrivi(["adopt", str(self.arrivi), str(self.letti), str(self.schede),
                         f"Instagram {post.get('id') or 'storia'}"], {"share": c["text"], "set": campi})
        return len(condivisi)

    def giro(self, oggi: str) -> dict[str, list[str]]:
        """Un riordino, con le regole di worker.md."""
        esito: dict[str, list[str]] = {k: [] for k in ("letti", "non disponibili", "riservati", "da riprovare")}
        self.adotta(oggi)
        attesa = [s for s in self.elenco("Stato=Da leggere")
                  if not str(s.get("Nota") or "").startswith("Duplicato") and s.get("Nota") != RISERVATO]
        attesa.sort(key=lambda s: (bool(s.get("Nota")), s["Catturato il"], s["name"]))
        guasti: list[tuple[dict[str, Any], str]] = []
        for i, s in enumerate(attesa):
            if i:
                self.script("post.py", "pause")
            letto = self.script("post.py", "read", "--language", "it", stdin=s["Link"])
            stato = letto["status"]
            if stato == "ok":
                self.completa(s, letto, oggi)
                esito["letti"].append(s["name"])
            elif stato == "unavailable":
                self.scrivi(["update", s["path"]], {"set": {"Titolo": "Post Instagram", "Stato": "Non disponibile",
                            "Elaborato il": {"date": oggi}, "Nota": "Il post non è più disponibile"}})
                esito["non disponibili"].append(s["name"])
            elif stato == "login_only":
                self.scrivi(["update", s["path"]], {"set": {"Nota": RISERVATO}})
                esito["riservati"].append(s["name"])
            else:
                guasti.append((s, "la connessione è scaduta"))
            if letto["work"]:
                assert "cleaned" in self.script("post.py", "clean", letto["work"])
        funziona = bool(esito["letti"] or esito["non disponibili"])
        for s, motivo in guasti:
            nota = str(s.get("Nota") or "")
            conta = (int(nota[1]) if nota.startswith("(") else 0) + (1 if funziona else 0)
            if conta >= 3:
                self.scrivi(["update", s["path"]], {"set": {"Titolo": "Post Instagram", "Stato": "Non disponibile",
                            "Elaborato il": {"date": oggi}, "Nota": f"Non letto dopo 3 tentativi: {motivo}"}})
                esito["non disponibili"].append(s["name"])
            else:
                self.scrivi(["update", s["path"]], {"set": {"Nota": f"({conta}/3) Non letto: {motivo}"}})
                esito["da riprovare"].append(s["name"])
        return esito

    def completa(self, scheda: dict[str, Any], letto: dict[str, Any], oggi: str) -> None:
        g = GIUDIZI[letto["id"]]
        copertina = self.script("vault.py", "attach", letto["thumbnail"], str(self.allegati), scheda["name"])
        sezioni = [{"heading": "Didascalia", "parts": [{"post": letto["caption"]}]}]
        if letto["transcript_blocks"]:
            sezioni.append({"heading": "Trascrizione", "parts": [{"post": b} for b in letto["transcript_blocks"]]})
        sezioni.append({"heading": "Testo a schermo", "parts": [{"post": g["schermo"]}]})
        self.scrivi(["update", scheda["path"]], {"set": {
            "Titolo": g["titolo"], "Categoria": g["categoria"], "Riassunto": g["riassunto"],
            "Prossima azione": g["azione"], "tags": g["tag"], **g["campi"], "Autore": letto["author"],
            "Didascalia": letto["caption"].splitlines()[0], "Copertina": copertina["link"], "Stato": "Elaborato",
            "Elaborato il": {"date": oggi}, "Nota": None}, "sections": sezioni})

    def esporta(self) -> list[dict[str, Any]]:
        uscita = []
        for s in self.elenco():
            s.pop("path")
            immagine = self.allegati / f"{s['name']}.jpg"
            if immagine.exists():
                s["immagine"] = "data:image/jpeg;base64," + base64.b64encode(immagine.read_bytes()).decode()
            uscita.append(s)
        return uscita


def prova(base: Path) -> tuple[Simulazione, list[dict[str, list[str]]]]:
    sim = Simulazione(base)
    giri = []
    for giorno, testi in (("2026-12-28", GIORNO_1), ("2026-12-29", GIORNO_2), ("2026-12-30", [])):
        sim.condividi(testi)
        giri.append(sim.giro(giorno))
    return sim, giri


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--uscita", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        sim, giri = prova(Path(tmp))
        for n, giro in enumerate(giri, start=1):
            print(f"Giorno {n}: " + "; ".join(f"{k} {len(v)}" for k, v in giro.items()))
        for s in sim.elenco():
            print(f"- {s['Categoria']:8} {s['Stato']:15} {s['Titolo']}  {s.get('Nota') or ''}")
        if args.uscita:
            args.uscita.write_text(json.dumps(sim.esporta(), ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
