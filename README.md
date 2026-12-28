# Graveyard Killer, versione leggera

Condividi un post di Instagram dal telefono: una volta al giorno il computer lo legge e lo archivia nella tua Libreria, in una di queste categorie: **Ricette, Libri, Film, Dischi, Grafica** (più **Altro** per tutto il resto).

È un fork di [andreadorizza/graveyard-killer](https://github.com/andreadorizza/graveyard-killer) 0.12.2, con licenza MIT. La documentazione di progetto completa è nel repository originale.

## Cosa cambia rispetto all'originale

- **Tolti:** login Instagram, importazione e recupero dei vecchi salvataggi, Codex e OpenCode.
- **Aggiunti:** le categorie qui sopra, già pronte nella configurazione, e una simulazione completa.
- **Corretto:** nei video con sfondo fermo, il fotogramma in cui cambia solo il testo (per esempio gli ingredienti) veniva scartato come doppione.

## Cosa serve

- Un piano Claude a pagamento e Claude Desktop sul computer.
- Notion, collegato a Claude in *Customize → Connectors* e installato sul telefono. Restano possibili Google Drive e Obsidian.
- Python 3. Gli altri strumenti (`yt-dlp`, `gallery-dl`, `ffmpeg`, trascrizione) li propone la configurazione.

## Installazione

1. In Claude Desktop apri *Customize → Plugins → Add marketplace* e incolla `https://github.com/vitobattista/graveyard-killer`.
2. In *Discover* aggiungi **Graveyard Killer**.
3. Nel tab Code apri una sessione in una cartella vuota e scrivi `Configura Graveyard Killer`.

## Limiti

- Il riordino parte solo con Claude Desktop aperto e il computer acceso.
- Legge i post senza il tuo account: quelli visibili solo a chi è iscritto restano segnaposto. Le Storie non si possono conservare.
- Il tasto "Salva" di Instagram non è leggibile: il post va condiviso.
- La condivisione da Instagram a Notion su iPhone non è ancora stata provata.

## Simulazione

```
python3 simulazione/simula.py
```

Tre giorni di riordino con post inventati. Gli script sono quelli veri; Instagram, la trascrizione e Notion sono sostituiti da controfigure, e i testi delle schede sono già scritti in `giudizi.json`. Serve solo `ffmpeg`. Tutti i test: `uv run pytest`.
