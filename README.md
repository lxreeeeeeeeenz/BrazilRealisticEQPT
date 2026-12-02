![BrazilRealisticEQPT](imagens/lancamento.png)

# BrazilRealisticEQPT

Gives Brazilian liveries for the ToLiss A320 (X-Plane 12) the equipment of the real aircraft.

It reads the registration from each livery folder, looks it up in a list of 164 LATAM Brasil aircraft and edits that livery's `livery.tlscfg`.

## How to use

You need Windows and Python 3. The app is in Portuguese.

1. Download this repository (Code > Download ZIP) and extract it.
2. Run `INICIAR.bat`.
3. If your aircraft is not selected, click Procurar and pick its folder.
4. Click Aplicar alterações.

## What it changes

- `has_DCDUs`: the CPDLC screens.
- `has_RwyOverrunProt`: ROW/ROPS. It only does something with the [ROWROPS mod](https://github.com/lxreeeeeeeeenz/ToLiss-A320-ROWROPS), which needs a genuine ToLiss A320 v1.2.1 build 1659. This tool does not check that your copy is genuine.

The standby instrument type is listed in the saved report (Salvar relatório) but not changed.

## Undo

Original files are saved in `_BrazilRealisticEQPT_backups` inside the aircraft folder. Copy `livery.tlscfg` back into its livery. The edited file keeps only the `key = value` lines.

## Fixing the list

`EQUIPAMENTOS_REAIS_BRASIL.txt` has one aircraft per line, under its type:

```
A320 NEO
PR-XBF ISIS - NO ROW/ROPS - NO DCDU - NO DRAMS
```

If something is wrong, open an issue.

Not affiliated with LATAM, ToLiss, Airbus or Laminar Research.
