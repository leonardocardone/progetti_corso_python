# main_selenium.py
import pandas as pd
import os
import time
import json
from datetime import datetime
from selenium_scraper import BorsaItalianaSeleniumScraper

def setup_folders():
    """Crea tutte le cartelle necessarie"""
    folders = [
        'input',
        'output/dati_scrapati',
        'output/logs',
        'output/debug/screenshots',
        'output/debug/pages'
    ]
    
    for folder in folders:
        os.makedirs(folder, exist_ok=True)
        print(f"✓ Cartella: {folder}")

def read_and_validate_excel(file_path):
    """
    Legge il file Excel e valida la struttura
    """
    try:
        print(f"\n📖 Lettura file: {file_path}")
        
        # Leggi il file Excel
        df = pd.read_excel(file_path, sheet_name=0)
        
        print(f"   Righe trovate: {len(df)}")
        print(f"   Colonne disponibili: {', '.join(df.columns)}")
        
        # Cerca le colonne ISIN e link
        isin_col = None
        link_col = None
        
        # Cerca colonna ISIN
        for col in df.columns:
            if 'ISIN' in str(col).upper():
                isin_col = col
                break
        
        # Cerca colonna con link Borsa Italiana
        for col in df.columns:
            if 'BORSA' in str(col).upper() and '1' in str(col):
                link_col = col
                break
        
        if not isin_col or not link_col:
            print("❌ Colonne necessarie non trovate!")
            print("   Cerca colonne con 'ISIN' e 'BORSA ITALIANA 1'")
            return None
        
        print(f"✓ Colonna ISIN: {isin_col}")
        print(f"✓ Colonna Link: {link_col}")
        
        # Estrai dati
        data_list = []
        for idx, row in df.iterrows():
            isin = str(row[isin_col]).strip()
            
            # Pulisci il link
            link = str(row[link_col]).strip()
            
            # Gestisci formule HYPERLINK di Excel
            if link.startswith('=HYPERLINK('):
                # Estrai URL dalla formula
                try:
                    parts = link.split('"')
                    if len(parts) >= 3:
                        link = parts[1]
                except:
                    link = ''
            
            if isin and isin != 'nan' and link and link != 'nan':
                data_list.append({
                    'isin': isin,
                    'url': link,
                    'row_excel': idx + 2  # Riga in Excel (+2 per header e 1-index)
                })
        
        print(f"✓ ISIN validi trovati: {len(data_list)}")
        return data_list
        
    except Exception as e:
        print(f"❌ Errore lettura Excel: {e}")
        return None

def save_results(results, timestamp):
    """
    Salva i risultati in formati diversi
    """
    if not results:
        print("⚠️ Nessun risultato da salvare")
        return
    
    # Converti in DataFrame
    df = pd.DataFrame(results)
    
    # Nome file con timestamp
    base_filename = f"risultati_scraping_{timestamp}"
    
    # Salva in Excel
    excel_file = f"output/dati_scrapati/{base_filename}.xlsx"
    df.to_excel(excel_file, index=False)
    print(f"💾 Excel salvato: {excel_file}")
    
    # Salva in CSV
    csv_file = f"output/dati_scrapati/{base_filename}.csv"
    df.to_csv(csv_file, index=False, encoding='utf-8-sig')
    print(f"💾 CSV salvato: {csv_file}")
    
    # Salva in JSON
    json_file = f"output/dati_scrapati/{base_filename}.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"💾 JSON salvato: {json_file}")
    
    return df

def generate_report(df):
    """
    Genera un report statistico
    """
    if df.empty:
        return
    
    print("\n" + "="*60)
    print("📊 REPORT FINALE")
    print("="*60)
    
    # Statistiche generali
    total = len(df)
    success = len(df[df['status'] == 'SUCCESS'])
    failed = total - success
    
    print(f"Totale ISIN processati: {total}")
    print(f"Successi: {success} ({success/total*100:.1f}%)")
    print(f"Falliti: {failed} ({failed/total*100:.1f}%)")
    
    # Metodi usati per trovare il prezzo
    if 'metodo_trovato' in df.columns:
        print("\nMetodi di ricerca usati:")
        metodi = df['metodo_trovato'].value_counts()
        for metodo, count in metodi.items():
            print(f"  {metodo}: {count}")
    
    # Esempi di prezzi trovati
    print("\n🎯 Esempi di prezzi trovati:")
    success_df = df[df['status'] == 'SUCCESS']
    for idx, row in success_df.head(5).iterrows():
        print(f"  {row['isin']}: {row.get('prezzo_riferimento', 'N/D')}")

def main():
    """
    Funzione principale del programma
    """
    print("="*70)
    print("🚀 SCRAPER BORSA ITALIANA - VERSIONE SELENIUM")
    print("="*70)
    
    # 1. Setup iniziale
    setup_folders()
    
    # 2. Leggi file Excel
    input_file = "input/NUOVA PROVA LEO.xlsx"
    
    if not os.path.exists(input_file):
        print(f"\n❌ File non trovato: {input_file}")
        print("   Inserisci il file Excel nella cartella 'input/'")
        return
    
    data_to_scrape = read_and_validate_excel(input_file)
    
    if not data_to_scrape:
        print("\n❌ Nessun dato valido da processare")
        return
    
    # 3. Chiedi quanti ISIN processare (per test)
    print(f"\n📋 ISIN disponibili: {len(data_to_scrape)}")
    print("Vuoi processare tutti gli ISIN o solo alcuni?")
    print("1. Processa tutti (completo)")
    print("2. Processa solo i primi N (test)")
    
    try:
        scelta = input("\nScelta (1 o 2): ").strip()
        
        if scelta == '2':
            n_test = input("Quanti ISIN vuoi processare per test? (default 3): ").strip()
            n_test = int(n_test) if n_test.isdigit() else 3
            data_to_scrape = data_to_scrape[:n_test]
            print(f"\n✅ Modalità TEST: processerò i primi {n_test} ISIN")
        else:
            print(f"\n✅ Modalità COMPLETA: processerò tutti i {len(data_to_scrape)} ISIN")
            
    except:
        print("\n⚠️ Input non valido, procedo con tutti gli ISIN")
    
    # 4. Inizializza scraper
    print("\n⚙️ Inizializzazione scraper Selenium...")
    scraper = BorsaItalianaSeleniumScraper(headless=True, timeout=20)
    
    # 5. Esegui scraping
    print("\n🎯 INIZIO SCRAPING...")
    print("-"*70)
    
    results = []
    timestamp_start = datetime.now()
    
    for i, item in enumerate(data_to_scrape, 1):
        print(f"\n[{i}/{len(data_to_scrape)}] ISIN: {item['isin']}")
        print(f"   URL: {item['url'][:80]}...")
        
        # Esegui scraping
        result = scraper.scrape_isin(item['isin'], item['url'])
        
        # Aggiungi info originali
        result['row_excel'] = item['row_excel']
        results.append(result)
        
        # Pausa casuale tra le richieste
        if i < len(data_to_scrape):
            pause = 1 + random.uniform(0.5, 2.0)
            print(f"   ⏸️  Pausa di {pause:.1f} secondi...")
            time.sleep(pause)
    
    # 6. Chiudi scraper
    scraper.close()
    
    # 7. Calcola tempo totale
    timestamp_end = datetime.now()
    tempo_totale = timestamp_end - timestamp_start
    print(f"\n⏱️  Tempo totale di esecuzione: {tempo_totale}")
    
    # 8. Salva risultati
    print("\n💾 Salvataggio risultati...")
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    df_results = save_results(results, timestamp_str)
    
    # 9. Genera report
    if df_results is not None:
        generate_report(df_results)
    
    # 10. Salva log dettagliato
    log_data = {
        'timestamp_inizio': timestamp_start.strftime("%Y-%m-%d %H:%M:%S"),
        'timestamp_fine': timestamp_end.strftime("%Y-%m-%d %H:%M:%S"),
        'tempo_totale': str(tempo_totale),
        'total_isin': len(data_to_scrape),
        'isint_elaborati': len(results),
        'configurazione': {
            'headless': True,
            'timeout': 20,
            'delay': "1-3 secondi"
        }
    }
    
    log_file = f"output/logs/log_{timestamp_str}.json"
    with open(log_file, 'w', encoding='utf-8') as f:
        json.dump(log_data, f, indent=2, ensure_ascii=False)
    
    print("\n" + "="*70)
    print("✅ PROGRAMMA COMPLETATO CON SUCCESSO!")
    print("="*70)
    print(f"\n📁 I risultati sono in: output/dati_scrapati/")
    print(f"📝 I log sono in: output/logs/")

if __name__ == "__main__":
    import random
    main()