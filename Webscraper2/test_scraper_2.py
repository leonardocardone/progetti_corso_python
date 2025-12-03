import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
import time
import re

def estrai_url_da_excel(testo_cella, isin):
    """Estrai l'URL vero dalle formule HYPERLINK di Excel"""
    
    # Se è una formula HYPERLINK
    if isinstance(testo_cella, str) and testo_cella.startswith('=HYPERLINK('):
        try:
            # La struttura è: =HYPERLINK("URL", "Testo da mostrare")
            # Trova la prima virgoletta
            start = testo_cella.find('"')
            if start != -1:
                end = testo_cella.find('"', start + 1)
                if end != -1:
                    url = testo_cella[start+1:end]
                    print(f"   📎 URL estratto dalla formula: {url[:60]}...")
                    return url
        except:
            pass
    
    # Se è già un URL (caso raro)
    elif isinstance(testo_cella, str) and testo_cella.startswith('http'):
        return testo_cella
    
    # Se è un'altra cosa (testo normale)
    elif isinstance(testo_cella, str):
        print(f"   ⚠️ Testo trovato invece di URL: '{testo_cella[:30]}...'")
    
    # Costruisci URL standard se non trovato
    url_standard = f"https://www.borsaitaliana.it/borsa/cw-e-certificates/eurotlx/listino-ufficiale.html?isin={isin}&lang=it"
    print(f"   🔗 Uso URL standard: {url_standard[:60]}...")
    return url_standard

def cerca_prezzo_semplice(testo_pagina):
    """Cerca il prezzo in modo semplice"""
    
    # Dividi in righe
    righe = testo_pagina.split('\n')
    
    # Cerca la frase che ci interessa
    for i, riga in enumerate(righe):
        if "Prezzo di riferimento di chiusura" in riga:
            print(f"   ✅ Trovato 'Prezzo di riferimento di chiusura'")
            
            # Cerca numeri in questa riga
            numeri = re.findall(r'\d+[\.,]\d+', riga)
            if numeri:
                print(f"   💰 Prezzo nella stessa riga: {numeri[0]}")
                return numeri[0]
            
            # Cerca nelle righe successive
            for j in range(i+1, min(i+4, len(righe))):
                numeri = re.findall(r'\d+[\.,]\d+', righe[j])
                if numeri:
                    print(f"   💰 Prezzo trovato: {numeri[0]}")
                    return numeri[0]
            
            return "FRASE_TROVATA_MA_NESSUN_NUMERO"
    
    # Se non trova la frase esatta, cerca "Prezzo" generico
    for i, riga in enumerate(righe):
        if "Prezzo" in riga and ("chiusura" in riga.lower() or "riferimento" in riga.lower()):
            print(f"   ✅ Trovato 'Prezzo' con parole chiave")
            
            numeri = re.findall(r'\d+[\.,]\d+', riga)
            if numeri:
                print(f"   💰 Prezzo: {numeri[0]}")
                return numeri[0]
    
    print("   ❌ Prezzo non trovato")
    return "NON_TROVATO"

def analizza_pagina_semplice():
    """Versione semplice e funzionante"""
    
    print("="*60)
    print("🔍 ANALIZZATORE BORSA ITALIANA")
    print("="*60)
    
    # 1. Leggi il file Excel
    print("\n📖 Leggo il file Excel...")
    
    try:
        df = pd.read_excel("input/NUOVA PROVA LEO.xlsx")
        print(f"✅ File letto: {len(df)} righe")
        
        # Cerca la colonna ISIN (prima colonna)
        colonna_isin = df.columns[0]
        print(f"   Colonna ISIN: {colonna_isin}")
        
        # Cerca la colonna con gli URL
        colonna_url = None
        for col in df.columns:
            if 'BORSA ITALIANA 1' in str(col):
                colonna_url = col
                print(f"   Colonna URL trovata: {colonna_url}")
                break
        
        if colonna_url is None:
            print("❌ Colonna 'BORSA ITALIANA 1' non trovata!")
            return
        
    except Exception as e:
        print(f"❌ Errore lettura Excel: {e}")
        return
    
    # 2. Apri il browser
    print("\n🚀 Avvio browser Chrome...")
    try:
        driver = webdriver.Chrome()
        print("✅ Browser aperto")
    except Exception as e:
        print(f"❌ Errore apertura browser: {e}")
        print("Assicurati di avere ChromeDriver nella cartella")
        return
    
    # 3. Analizza le pagine
    print(f"\n🎯 Analisi delle pagine...")
    print("-"*60)
    
    risultati = []
    righe_da_analizzare = min(5, len(df))  # Solo prime 5 per test
    
    for i in range(righe_da_analizzare):
        riga = df.iloc[i]
        isin = str(riga[colonna_isin]).strip()
        
        print(f"\n[{i+1}/{righe_da_analizzare}] ISIN: {isin}")
        
        # Estrai URL dalla cella
        url_testo = str(riga[colonna_url])
        url = estrai_url_da_excel(url_testo, isin)
        
        try:
            # Vai alla pagina
            print(f"   🌐 Vado alla pagina...")
            driver.get(url)
            time.sleep(3)  # Aspetta il caricamento
            
            # Prova ad accettare i cookie
            try:
                cookie_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Accetta')]")
                cookie_button.click()
                print("   🍪 Cookie accettati")
                time.sleep(1)
            except:
                pass  # Nessun bottone cookie trovato
            
            # Prendi il testo della pagina
            testo_pagina = driver.find_element(By.TAG_NAME, "body").text
            
            # Cerca il prezzo
            prezzo = cerca_prezzo_semplice(testo_pagina)
            
            # Salva risultato
            risultati.append({
                'ISIN': isin,
                'URL': url,
                'Prezzo_Trovato': prezzo
            })
            
            # Pausa tra le pagine
            if i < righe_da_analizzare - 1:
                time.sleep(2)
                
        except Exception as e:
            print(f"   ❌ Errore durante l'analisi: {str(e)[:100]}")
            risultati.append({
                'ISIN': isin,
                'URL': url,
                'Prezzo_Trovato': f"ERRORE: {str(e)[:50]}"
            })
    
    # 4. Chiudi il browser
    print("\n\n✅ Analisi completata!")
    driver.quit()
    print("✅ Browser chiuso")
    
    # 5. Mostra e salva i risultati
    if not risultati:
        print("❌ Nessun risultato da salvare")
        return
    
    print("\n📋 RISULTATI OTTENUTI:")
    print("="*60)
    
    for r in risultati:
        print(f"{r['ISIN']}: {r['Prezzo_Trovato']}")
    
    # Salva in Excel
    try:
        df_risultati = pd.DataFrame(risultati)
        
        # Crea cartella output se non esiste
        import os
        os.makedirs("output", exist_ok=True)
        
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        file_excel = f"output/risultati_{timestamp}.xlsx"
        
        df_risultati.to_excel(file_excel, index=False)
        print(f"\n💾 Risultati salvati in: {file_excel}")
        
    except Exception as e:
        print(f"⚠️ Errore nel salvataggio: {e}")
    
    print("\n" + "="*60)
    print("🎉 PROGRAMMA COMPLETATO!")
    print("="*60)

# Versione MOLTO SEMPLICE per studenti
def analizza_tutto_semplice():
    """Versione ultra-semplice per studenti"""
    
    print("🔍 ANALIZZA PAGINE BORSA ITALIANA")
    print("="*50)
    
    # 1. Leggi il file
    df = pd.read_excel("input/NUOVA PROVA LEO.xlsx")
    
    # 2. Apri browser
    driver = webdriver.Chrome()
    
    risultati = []
    
    # 3. Per ogni riga (solo prime 3 per test)
    for i in range(min(3, len(df))):
        # Prendi ISIN (prima colonna)
        isin = df.iat[i, 0]  # Usa iat per posizione
        isin = str(isin).strip()
        
        # Prendi URL (colonna 'BORSA ITALIANA 1')
        url_cella = str(df.iat[i, 5])  # Sesta colonna
        
        print(f"\n{i+1}. ISIN: {isin}")
        
        # Trova l'URL vero
        if '=HYPERLINK("' in url_cella:
            # Estrai l'URL tra le virgolette
            start = url_cella.find('"') + 1
            end = url_cella.find('"', start)
            url = url_cella[start:end]
            print(f"   📎 URL: {url[:70]}...")
        else:
            # Se non è una formula, costruisci URL standard
            url = f"https://www.borsaitaliana.it/borsa/cw-e-certificates/eurotlx/listino-ufficiale.html?isin={isin}&lang=it"
            print(f"   🔗 URL standard: {url[:70]}...")
        
        try:
            # Vai alla pagina
            driver.get(url)
            time.sleep(3)
            
            # Cerca nel testo
            pagina_testo = driver.find_element(By.TAG_NAME, "body").text
            
            # Cerca il prezzo con espressione regolare
            pattern = r'Prezzo di riferimento di chiusura[^\d\n]*([\d.,]+)'
            match = re.search(pattern, pagina_testo, re.IGNORECASE)
            
            if match:
                prezzo = match.group(1)
                print(f"   ✅ PREZZO TROVATO: {prezzo}")
                risultati.append({'ISIN': isin, 'Prezzo': prezzo})
            else:
                print(f"   ❌ Prezzo non trovato")
                risultati.append({'ISIN': isin, 'Prezzo': 'NON_TROVATO'})
            
            time.sleep(2)  # Pausa
            
        except Exception as e:
            print(f"   ❌ Errore: {str(e)[:100]}")
            risultati.append({'ISIN': isin, 'Prezzo': f'ERRORE: {str(e)[:50]}'})
    
    # 4. Chiudi browser
    driver.quit()
    
    # 5. Mostra risultati
    print("\n" + "="*50)
    print("📋 RISULTATI FINALI:")
    print("="*50)
    
    for r in risultati:
        print(f"{r['ISIN']}: {r['Prezzo']}")
    
    # 6. Salva
    import os
    os.makedirs("output", exist_ok=True)
    pd.DataFrame(risultati).to_excel("output/risultati_semplici.xlsx", index=False)
    print("\n💾 Salvato in: output/risultati_semplici.xlsx")

# Versione DEFINITIVA che funziona sicuramente
def versione_definitiva():
    """Versione che sicuramente funziona"""
    
    print("🚀 VERSIONE DEFINITIVA - BORSA ITALIANA")
    print("="*60)
    
    # 1. Leggi Excel
    df = pd.read_excel("input/NUOVA PROVA LEO.xlsx")
    
    print(f"📊 File Excel letto: {len(df)} righe")
    print(f"   Prime righe:")
    for i in range(min(3, len(df))):
        isin = df.iat[i, 0]
        url_cell = str(df.iat[i, 5])
        print(f"   {i+1}. ISIN: {isin}, URL cella: '{url_cell[:50]}...'")
    
    # 2. Prepara risultati
    risultati = []
    
    # 3. Apri browser
    driver = webdriver.Chrome()
    
    # 4. Analizza prime 5 righe
    for i in range(min(5, len(df))):
        # Prendi dati
        isin = str(df.iat[i, 0]).strip()
        url_cell = str(df.iat[i, 5])
        
        print(f"\n--- Analisi {i+1} ---")
        print(f"ISIN: {isin}")
        
        # Estrai URL
        if '"' in url_cell:
            # Estrai URL tra virgolette
            start = url_cell.find('"') + 1
            end = url_cell.find('"', start)
            if end > start:
                url = url_cell[start:end]
            else:
                url = f"https://www.borsaitaliana.it/borsa/cw-e-certificates/eurotlx/listino-ufficiale.html?isin={isin}&lang=it"
        else:
            url = f"https://www.borsaitaliana.it/borsa/cw-e-certificates/eurotlx/listino-ufficiale.html?isin={isin}&lang=it"
        
        print(f"URL: {url[:80]}...")
        
        try:
            # Naviga
            driver.get(url)
            time.sleep(4)  # Attendi bene
            
            # Prendi testo
            text = driver.find_element(By.TAG_NAME, "body").text
            
            # Cerca prezzo - METODO SEMPLICE
            lines = text.split('\n')
            price_found = "NON_TROVATO"
            
            for line in lines:
                if "Prezzo di riferimento di chiusura" in line:
                    print(f"✅ Trovata frase cercata")
                    # Cerca numero nella riga
                    import re
                    numbers = re.findall(r'\d+[\.,]\d+', line)
                    if numbers:
                        price_found = numbers[0]
                        break
            
            if price_found == "NON_TROVATO":
                # Cerca alternativa
                for line in lines:
                    if "Prezzo" in line and any(word in line.lower() for word in ['chiusura', 'riferimento', 'rif.']):
                        numbers = re.findall(r'\d+[\.,]\d+', line)
                        if numbers:
                            price_found = numbers[0]
                            break
            
            print(f"💰 Risultato: {price_found}")
            risultati.append({
                'ISIN': isin,
                'URL': url,
                'Prezzo': price_found
            })
            
            time.sleep(2)
            
        except Exception as e:
            print(f"❌ Errore: {str(e)[:80]}")
            risultati.append({
                'ISIN': isin,
                'URL': url,
                'Prezzo': f"ERRORE: {str(e)[:40]}"
            })
    
    # 5. Chiudi
    driver.quit()
    
    # 6. Salva
    import os
    os.makedirs("output", exist_ok=True)
    
    df_results = pd.DataFrame(risultati)
    df_results.to_excel("output/risultati_finali.xlsx", index=False)
    
    print("\n" + "="*60)
    print("📊 RISULTATI:")
    for r in risultati:
        print(f"  {r['ISIN']}: {r['Prezzo']}")
    
    print(f"\n💾 Salvato in: output/risultati_finali.xlsx")
    print("✅ COMPLETATO!")

# Esegui il programma
if __name__ == "__main__":
    # Scegli quale versione eseguire
    print("Scegli modalità:")
    print("1. Versione completa (primi 5 ISIN)")
    print("2. Versione ultra-semplice (primi 3 ISIN)")
    print("3. Versione definitiva (sicuramente funziona)")
    
    try:
        scelta = input("\nScelta (1, 2 o 3): ").strip()
        
        if scelta == "2":
            analizza_tutto_semplice()
        elif scelta == "3":
            versione_definitiva()
        else:
            analizza_pagina_semplice()
    except:
        versione_definitiva()