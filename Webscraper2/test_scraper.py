from selenium import webdriver
from selenium.webdriver.common.by import By
import time
import re

def trova_prezzo_facile():
    """Versione facile per studenti"""
    
    isin = "XS2173127957"
    url = f"https://www.borsaitaliana.it/borsa/cw-e-certificates/eurotlx/listino-ufficiale.html?isin={isin}&lang=it"
    
    print(f"🔍 Cerco prezzo per: {isin}")
    
    # 1. Apri browser
    driver = webdriver.Chrome()
    
    # 2. Vai alla pagina
    driver.get(url)
    time.sleep(3)  # Aspetta
    
    # 3. Clicca "Accetta" se vedi il bottone
    try:
        # Cerca il bottone "Accetta"
        accetta_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Accetta')]")
        accetta_button.click()
        print("✅ Cookie accettati")
        time.sleep(1)
    except:
        print("ℹ️ Nessun bottone cookie trovato")
    
    # 4. Cerca il prezzo
    prezzo = "NON_TROVATO"
    
    # Metodo A: Cerca nel testo
    testo_pagina = driver.find_element(By.TAG_NAME, "body").text
    
    # Dividi in righe
    righe = testo_pagina.split('\n')
    
    print(f"\n📝 Analizzo {len(righe)} righe...")
    
    for i, riga in enumerate(righe):
        if "Prezzo" in riga and ("riferimento" in riga.lower() or "chiusura" in riga.lower()):
            print(f"\n🎯 TROVATO alla riga {i}:")
            print(f"   '{riga}'")
            
            # Cerca numero in questa riga
            import re
            numeri = re.findall(r'\d+[\.,]\d+', riga)
            if numeri:
                prezzo = numeri[0]
                print(f"💰 Prezzo trovato: {prezzo}")
                break
            
            # Se non in questa riga, cerca nelle prossime
            for j in range(i+1, min(i+4, len(righe))):
                numeri = re.findall(r'\d+[\.,]\d+', righe[j])
                if numeri:
                    prezzo = numeri[0]
                    print(f"💰 Prezzo nella riga {j}: {prezzo}")
                    break
            break
    
    # Se non trovato, cerca semplicemente "Prezzo"
    if prezzo == "NON_TROVATO":
        print("\n🔄 Cerco semplicemente 'Prezzo'...")
        for i, riga in enumerate(righe):
            if "Prezzo" in riga:
                numeri = re.findall(r'\d+[\.,]\d+', riga)
                if numeri:
                    prezzo = numeri[0]
                    print(f"💰 Prezzo trovato (riga {i}): {prezzo}")
                    break
    
    # 5. Risultato
    print(f"\n🎯 RISULTATO: {prezzo}")
    
    # 6. Chiudi
    driver.quit()
    print("✅ Fine")
    
    return prezzo

if __name__ == "__main__":
    trova_prezzo_facile()