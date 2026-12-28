"""La simulazione completa, tre giorni di riordino, con le regole che non devono rompersi."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "simulazione"))
import simula  # noqa: E402


@pytest.mark.skipif(sys.platform == "win32" or not shutil.which("ffmpeg"), reason="serve ffmpeg, e i finti sono script Unix")
def test_tre_giorni_dal_post_condiviso_alla_scheda(tmp_path: Path) -> None:
    sim, giri = simula.prova(tmp_path)
    schede = {s["name"]: s for s in sim.elenco()}

    assert [len(g["letti"]) for g in giri] == [6, 0, 0]
    elaborate = [s for s in schede.values() if s["Stato"] == "Elaborato"]
    assert sorted(s["Categoria"] for s in elaborate) == ["Dischi", "Film", "Grafica", "Grafica", "Libri", "Ricette"]
    assert not any(s["Titolo"].startswith("⏳") for s in elaborate)
    assert all((sim.allegati / f"{s['name']}.jpg").is_file() for s in elaborate)
    # i doppioni aspettano l'utente, il post riservato non viene riletto, quello guasto resta in attesa
    assert len([s for s in schede.values() if str(s.get("Nota") or "").startswith("Duplicato")]) == 2
    assert giri[0]["riservati"] == ["Instagram SIMriserva1"] and not giri[1]["riservati"]
    assert schede["Instagram SIMguasto01"]["Nota"].startswith("(1/3)")
    # nessun video resta sul computer
    assert not list((tmp_path / "tmp").iterdir())
    assert not sim.script("vault.py", "shares", str(sim.arrivi), str(sim.letti))["shares"]
