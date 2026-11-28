# Sistema di Gestione delle Spese Personali e del Budget

Applicazione da riga di comando (CLI) sviluppata in **Python** con database relazionale **SQLite** per registrare spese, gestire categorie, impostare budget mensili e generare report riepilogativi.

## Struttura del repository

- `src/main.py`: codice sorgente principale con menu interattivo, validazione input, operazioni CRUD e report.
- `sql/database.sql`: definizione delle tabelle (`categorie`, `spese`, `budget_mensili`), vincoli d'integrità e dati iniziali di esempio.
- `demo/`: cartella destinata al materiale multimediale / video dimostrativo del progetto.
- `README.md`: documentazione del progetto.

## Requisiti

- Python 3.x (il modulo `sqlite3` è già incluso nella libreria standard di Python).

## Avvio rapido

Dalla cartella principale del progetto (`PersonalExpenseSystem`), esegui:

```bash
python src/main.py