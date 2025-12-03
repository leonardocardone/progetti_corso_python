# main2.py
import pandas as pd
import os
import time
from datetime import datetime
from scraper import BorsaItalianaScraper

def setup_folders():
    """Crea le cartelle necessarie se non esistono"""
    folders = ['input', 'output/dati_scrapati', 'output/logs']
    for folder in folders:
        os.makedirs(folder, exist_ok=True)
        print(f"✓ Cartella creata/verificata: {folder}")

def read_excel_file(file_path):
    """Legge il file Excel e estrae ISIN e link"""
    try:
        print(f"📖 Leggendo file Excel: {file_path}")
        
        # Leggi il file Excel
        df = pd.read_excel(file_path, sheet_name=0)  # prima sheet
        
        # Verifica che le colonne esistano
        required_columns = ['ISIN', 'BORSA ITALIANA 1']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            print(f"❌ Colonne mancanti: {missing_columns}")
            print("Colonne disponibili:", df.columns.tolist())
            return None
        
        # Estrai ISIN e link
        data = []
        for index, row in df.iterrows():
            isin = str(row['ISIN']).strip()
            link = str(row['BORSA ITALIANA 1']).strip()
            
            # Estrai l'URL dal link (potrebbe essere un hyperlink di Excel)
            if '=HYPERLINK' in link:
                # Estrai URL dalla formula HYPERLINK
                url_start = link.find('"') + 1
                url_end = link.find('"', url_start)
                url = link[url_start:url_end]
            else:
                url = link
            
            data.append({
                'isin': isin,
                'url': url,
                'row_index': index + 2  # +2 perché Excel parte da 1 e header è riga 1
            })
        
        print(f"✓ Trovati {len(data)} ISIN da processare")
        return data
        
    except Exception as e:
        print(f"❌ Errore nella lettura del file Excel: {e}")
        return None

def main():
    """Funzione principale del programma"""
    print("=" * 60)
    print("🔄 AVVIO PROGRAMMA DI SCRAPING BORSA ITALIANA")
    print("=" * 60)
    
    # 1. Setup cartelle
    setup_folders()
    
    # 2. Leggi il file Excel di input
    input_file = "input/NUOVA PROVA LEO.xlsx"
    
    if not os.path.exists(input_file):
        print(f"❌ File non trovato: {input_file}")
        print("Assicurati che il file sia nella cartella 'input/'")
        return
    
    data_to_scrape = read_excel_file(input_file)
    
    if not data_to_scrape:
        print("❌ Nessun dato da processare")
        return
    
    # 3. Crea istanza dello scraper
    scraper = BorsaItalianaScraper()
    
    # 4. Crea file di log
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = f"output/logs/scraping_log_{timestamp}.csv"
    
    # 5. Esegui scraping per ogni ISIN
    results = []
    
    print(f"\n🎯 Inizio scraping di {len(data_to_scrape)} certificati...")
    print("-" * 60)
    
    for i, item in enumerate(data_to_scrape, 1):
        print(f"\n[{i}/{len(data_to_scrape)}] Processing ISIN: {item['isin']}")
        print(f"   URL: {item['url']}")
        
        try:
            # Esegui scraping
            scraped_data = scraper.scrape_page(item['url'], item['isin'])
            
            if scraped_data:
                # Aggiungi dati originali
                scraped_data.update({
                    'isin': item['isin'],
                    'url': item['url'],
                    'row_index': item['row_index'],
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'status': 'SUCCESS'
                })
                results.append(scraped_data)
                print(f"   ✓ Dati estratti con successo")
            else:
                print(f"   ⚠️ Nessun dato estratto")
                results.append({
                    'isin': item['isin'],
                    'url': item['url'],
                    'row_index': item['row_index'],
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'status': 'NO_DATA'
                })
                
        except Exception as e:
            print(f"   ❌ Errore durante lo scraping: {e}")
            results.append({
                'isin': item['isin'],
                'url': item['url'],
                'row_index': item['row_index'],
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'status': f'ERROR: {str(e)}'
            })
        
        # Pausa per non sovraccaricare il server
        if i < len(data_to_scrape):
            time.sleep(1)  # 1 secondo di pausa tra le richieste
    
    # 6. Salva i risultati
    if results:
        # Converti in DataFrame
        df_results = pd.DataFrame(results)
        
        # Salva in Excel
        output_file = f"output/dati_scrapati/risultati_{timestamp}.xlsx"
        df_results.to_excel(output_file, index=False)
        print(f"\n💾 Risultati salvati in: {output_file}")
        
        # Salva log
        df_results.to_csv(log_file, index=False)
        print(f"📝 Log salvato in: {log_file}")
        
        # Statistiche
        success_count = len([r for r in results if r['status'] == 'SUCCESS'])
        print(f"\n📊 STATISTICHE:")
        print(f"   Totali: {len(results)}")
        print(f"   Successi: {success_count}")
        print(f"   Falliti/No Data: {len(results) - success_count}")
    
    print("\n" + "=" * 60)
    print("✅ PROGRAMMA COMPLETATO")
    print("=" * 60)

if __name__ == "__main__":
    main()
