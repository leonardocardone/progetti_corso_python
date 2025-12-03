from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import time
import pandas as pd
import os
from datetime import datetime

class BorsaItalianaScraper:
    def __init__(self, headless=True):
        """Inizializza il browser Chrome"""
        self.headless = headless
        self.driver = self._setup_browser()
        
    def _setup_browser(self):
        """Configura il browser Chrome"""
        options = Options()
        
        if self.headless:
            options.add_argument("--headless")
        
        # Opzioni base
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")
        
        # Crea il driver
        driver = webdriver.Chrome(options=options)
        return driver
    
    def cerca_testo_pagina(self, testo):
        """Cerca se un testo è presente nella pagina"""
        try:
            paginetesto = self.driver.find_element(By.TAG_NAME, "body").text
            return testo.lower() in paginetesto.lower()
        except:
            return False
    
    def estrai_dati(self, isin):
        """Estrae i dati dalla pagina corrente"""
        dati = {
            'isin': isin,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'pagina_caricata': 'SI'
        }
        
        try:
            # 1. Prendi tutto il testo della pagina
            testo_pagina = self.driver.find_element(By.TAG_NAME, "body").text
            
            # 2. Cerca "Prezzo" nel testo
            if 'Prezzo' in testo_pagina:
                # Cerca numeri vicino alla parola "Prezzo"
                righe = testo_pagina.split('\n')
                for i, riga in enumerate(righe):
                    if 'Prezzo' in riga:
                        # Prossime righe potrebbero avere il valore
                        for j in range(i, min(i+3, len(righe))):
                            # Cerca numeri con virgola o punto
                            import re
                            numeri = re.findall(r'\d+[\.,]\d+', righe[j])
                            if numeri:
                                dati['prezzo_trovato'] = numeri[0]
                                break
            
            # 3. Cerca il titolo della pagina
            try:
                dati['titolo_pagina'] = self.driver.title
            except:
                dati['titolo_pagina'] = 'Non trovato'
                
            # 4. Salva screenshot per debug
            self._salva_screenshot(isin)
            
        except Exception as e:
            dati['errore'] = str(e)[:100]
        
        return dati
    
    def _salva_screenshot(self, isin):
        """Salva uno screenshot della pagina"""
        try:
            cartella = "output/screenshots/"
            os.makedirs(cartella, exist_ok=True)
            nomefile = f"{cartella}{isin}_{datetime.now().strftime('%H%M%S')}.png"
            self.driver.save_screenshot(nomefile)
        except:
            pass
    
    def chiudi(self):
        """Chiude il browser"""
        if self.driver:
            self.driver.quit()

def leggi_file_excel():
    """Legge il file Excel con ISIN e URL"""
    try:
        # Leggi il file
        df = pd.read_excel("input/NUOVA PROVA LEO.xlsx")
        
        # Cerca le colonne giuste
        colonne = df.columns
        
        # Trova colonna ISIN
        colonna_isin = None
        for col in colonne:
            if 'ISIN' in str(col).upper():
                colonna_isin = col
                break
        
        # Trova colonna URL
        colonna_url = None
        for col in colonne:
            if 'BORSA' in str(col).upper() and '1' in str(col):
                colonna_url = col
                break
        
        if not colonna_isin or not colonna_url:
            print("❌ Colonne non trovate! Cerca colonne con 'ISIN' e 'BORSA ITALIANA 1'")
            return []
        
        # Prepara i dati
        dati = []
        for idx, riga in df.iterrows():
            isin = str(riga[colonna_isin]).strip()
            url = str(riga[colonna_url]).strip()
            
            # Pulisci URL da formule Excel
            if url.startswith('=HYPERLINK('):
                # Estrai URL tra virgolette
                parti = url.split('"')
                if len(parti) >= 3:
                    url = parti[1]
            
            if isin and isin != 'nan' and url and url != 'nan':
                dati.append({
                    'isin': isin,
                    'url': url,
                    'riga_excel': idx + 2
                })
        
        return dati
        
    except Exception as e:
        print(f"❌ Errore lettura Excel: {e}")
        return []

def main():
    """Programma principale"""
    print("="*50)
    print("🎓 SCRAPER SEMPLICE PER STUDENTI")
    print("="*50)
    
    # 1. Crea cartelle necessarie
    os.makedirs("input", exist_ok=True)
    os.makedirs("output", exist_ok=True)
    os.makedirs("output/screenshots", exist_ok=True)
    
    # 2. Leggi il file Excel
    print("\n📖 Leggo il file Excel...")
    dati_da_scrapare = leggi_file_excel()
    
    if not dati_da_scrapare:
        print("❌ Nessun dato da processare!")
        return
    
    print(f"✅ Trovati {len(dati_da_scrapare)} ISIN")
    
    # 3. Chiedi quanti ISIN processare
    print("\nQuanti ISIN vuoi processare?")
    print(f"1. Tutti ({len(dati_da_scrapare)})")
    print("2. Solo i primi 3 (per test)")
    
    scelta = input("\nScelta (1 o 2): ")
    
    if scelta == "2":
        dati_da_scrapare = dati_da_scrapare[:3]
        print("✅ Modalità TEST: processerò 3 ISIN")
    else:
        print(f"✅ Modalità COMPLETA: processerò {len(dati_da_scrapare)} ISIN")
    
    # 4. Crea lo scraper
    print("\n⚙️ Avvio il browser...")
    scraper = BorsaItalianaScraper(headless=True)
    
    # 5. Esegui lo scraping
    risultati = []
    
    print(f"\n🎯 Inizio scraping...")
    print("-"*50)
    
    for i, dato in enumerate(dati_da_scrapare, 1):
        print(f"\n[{i}/{len(dati_da_scrapare)}] ISIN: {dato['isin']}")
        
        try:
            # Vai alla pagina
            scraper.driver.get(dato['url'])
            time.sleep(3)  # Attendi caricamento
            
            # Estrai dati
            risultato = scraper.estrai_dati(dato['isin'])
            risultato['url'] = dato['url']
            risultato['riga_excel'] = dato['riga_excel']
            
            risultati.append(risultato)
            
            print(f"   ✓ Pagina caricata")
            
            # Pausa tra le richieste
            if i < len(dati_da_scrapare):
                time.sleep(1)
                
        except Exception as e:
            print(f"   ❌ Errore: {e}")
            risultati.append({
                'isin': dato['isin'],
                'url': dato['url'],
                'errore': str(e),
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
    
    # 6. Chiudi il browser
    scraper.chiudi()
    
    # 7. Salva i risultati
    print("\n💾 Salvo i risultati...")
    
    if risultati:
        # Crea DataFrame
        df_risultati = pd.DataFrame(risultati)
        
        # Salva in Excel
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_excel = f"output/risultati_{timestamp}.xlsx"
        df_risultati.to_excel(file_excel, index=False)
        
        # Salva in CSV
        file_csv = f"output/risultati_{timestamp}.csv"
        df_risultati.to_csv(file_csv, index=False, encoding='utf-8')
        
        print(f"✅ Excel salvato: {file_excel}")
        print(f"✅ CSV salvato: {file_csv}")
        
        # Mostra statistiche
        print(f"\n📊 STATISTICHE:")
        print(f"   Totale: {len(risultati)}")
        successi = len([r for r in risultati if 'pagina_caricata' in r and r['pagina_caricata'] == 'SI'])
        print(f"   Successi: {successi}")
    
    print("\n" + "="*50)
    print("🎉 PROGRAMMA COMPLETATO!")
    print("="*50)

if __name__ == "__main__":
    main()