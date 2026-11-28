import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "spese_personali.db"
SQL_INIT_PATH = BASE_DIR / "sql" / "database.sql"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def inizializza_db() -> None:
    if SQL_INIT_PATH.exists():
        with get_connection() as conn:
            conn.executescript(SQL_INIT_PATH.read_text(encoding="utf-8"))
            conn.commit()


def gestisci_categorie() -> None:
    print("\n--- GESTIONE CATEGORIE ---")
    nome = input("Inserisci il nome della categoria: ").strip()

    if not nome:
        print("Errore: il nome della categoria non può essere vuoto.")
        return

    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id FROM categorie WHERE lower(nome) = lower(?);", (nome,))
        if cur.fetchone():
            print("La categoria esiste già.")
            return

        cur.execute("INSERT INTO categorie (nome) VALUES (?);", (nome,))
        conn.commit()
        print("Categoria inserita correttamente.")


def inserisci_spesa() -> None:
    print("\n--- INSERISCI SPESA ---")
    data_spesa = input("Data (formato YYYY-MM-DD): ").strip()
    importo_str = input("Importo: ").strip().replace(",", ".")

    try:
        importo = float(importo_str)
    except ValueError:
        print("Errore: l'importo deve essere un numero valido.")
        return

    if importo <= 0:
        print("Errore: l'importo deve essere maggiore di zero.")
        return

    nome_categoria = input("Nome della categoria: ").strip()
    descrizione = input("Descrizione facoltativa: ").strip()

    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id FROM categorie WHERE lower(nome) = lower(?);", (nome_categoria,))
        riga_cat = cur.fetchone()
        if not riga_cat:
            print("Errore: la categoria non esiste.")
            return

        cur.execute(
            """
            INSERT INTO spese (data_spesa, importo, categoria_id, descrizione)
            VALUES (?, ?, ?, ?);
            """,
            (data_spesa, importo, riga_cat[0], descrizione if descrizione else None),
        )
        conn.commit()
        print("Spesa inserita correttamente.")


def definisci_budget_mensile() -> None:
    print("\n--- DEFINISCI BUDGET MENSILE ---")
    mese = input("Mese (formato YYYY-MM): ").strip()
    nome_categoria = input("Nome della categoria: ").strip()
    budget_str = input("Importo del budget: ").strip().replace(",", ".")

    try:
        budget = float(budget_str)
    except ValueError:
        print("Errore: il budget deve essere un numero valido.")
        return

    if budget <= 0:
        print("Errore: il budget deve essere maggiore di zero.")
        return

    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id FROM categorie WHERE lower(nome) = lower(?);", (nome_categoria,))
        riga_cat = cur.fetchone()
        if not riga_cat:
            print("Errore: la categoria non esiste.")
            return

        cur.execute(
            """
            INSERT INTO budget_mensili (mese, categoria_id, importo_budget)
            VALUES (?, ?, ?)
            ON CONFLICT(mese, categoria_id)
            DO UPDATE SET importo_budget = excluded.importo_budget;
            """,
            (mese, categoria_id := riga_cat[0], budget),
        )
        conn.commit()
        print("Budget mensile salvato correttamente.")


def report_totale_per_categoria() -> None:
    print("\n--- TOTALE SPESE PER CATEGORIA ---")
    print(f"{'Categoria':<20} {'Totale Speso':>12}")
    print("-" * 34)

    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT c.nome, COALESCE(SUM(s.importo), 0.0) AS totale
            FROM categorie c
            LEFT JOIN spese s ON s.categoria_id = c.id
            GROUP BY c.id, c.nome
            ORDER BY c.nome ASC;
            """
        )
        for nome_cat, totale in cur.fetchall():
            print(f"{nome_cat:<20} {totale:>12.2f}")


def report_spese_vs_budget() -> None:
    print("\n--- SPESE MENSILI VS BUDGET ---")
    mese = input("Inserisci il mese (formato YYYY-MM): ").strip()

    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT
                b.mese,
                c.nome,
                b.importo_budget,
                COALESCE(SUM(s.importo), 0.0) AS speso
            FROM budget_mensili b
            JOIN categorie c ON c.id = b.categoria_id
            LEFT JOIN spese s
                ON s.categoria_id = b.categoria_id
                AND substr(s.data_spesa, 1, 7) = b.mese
            WHERE b.mese = ?
            GROUP BY b.id, b.mese, c.nome, b.importo_budget
            ORDER BY c.nome ASC;
            """,
            (mese,),
        )
        righe = cur.fetchall()
        if not righe:
            print(f"Nessun budget impostato per il mese {mese}.")
            return

        for m, nome_cat, budget, speso in righe:
            stato = "SUPERAMENTO BUDGET" if speso > budget else "ENTRO IL BUDGET"
            print(f"\nMese: {m}")
            print(f"Categoria: {nome_cat}")
            print(f"Budget: {budget:.2f}")
            print(f"Speso: {speso:.2f}")
            print(f"Stato: {stato}")


def report_elenco_spese() -> None:
    print("\n--- ELENCO COMPLETO DELLE SPESE ---")
    print(f"{'Data':<12} {'Categoria':<16} {'Importo':>10}  {'Descrizione'}")
    print("-" * 62)

    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT s.data_spesa, c.nome, s.importo, COALESCE(s.descrizione, '')
            FROM spese s
            JOIN categorie c ON c.id = s.categoria_id
            ORDER BY s.data_spesa ASC, s.id ASC;
            """
        )
        for data_s, nome_cat, importo, desc in cur.fetchall():
            print(f"{data_s:<12} {nome_cat:<16} {importo:>10.2f}  {desc}")


def visualizza_report() -> None:
    while True:
        print("\nMenu dei Report")
        print("1. Totale spese per categoria")
        print("2. Spese mensili vs budget")
        print("3. Elenco completo delle spese ordinate per data")
        print("4. Ritorna al menu principale")
        scelta = input("Inserisci la tua scelta: ").strip()

        if scelta == "1":
            report_totale_per_categoria()
        elif scelta == "2":
            report_spese_vs_budget()
        elif scelta == "3":
            report_elenco_spese()
        elif scelta == "4":
            break
        else:
            print("Scelta non valida. Riprovare.")


def mostra_menu_principale() -> None:
    print("\nSISTEMA SPESE PERSONALI")
    print("1. Gestione Categorie")
    print("2. Inserisci Spesa")
    print("3. Definisci Budget Mensile")
    print("4. Visualizza Report")
    print("5. Esci")


def main() -> None:
    print("Benvenuto nel Sistema di Gestione delle Spese Personali e del Budget!")
    inizializza_db()

    while True:
        mostra_menu_principale()
        scelta = input("Inserisci la tua scelta: ").strip()

        if scelta == "1":
            gestisci_categorie()
        elif scelta == "2":
            inserisci_spesa()
        elif scelta == "3":
            definisci_budget_mensile()
        elif scelta == "4":
            visualizza_report()
        elif scelta == "5":
            print("Uscita dal programma. A presto!")
            break
        else:
            print("Scelta non valida. Riprovare.")


if __name__ == "__main__":
    main()