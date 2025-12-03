from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import re

def test_singolo_isin():
    """Test visivo per vedere la pagina"""
    print("🧪 TEST VISIVO - BROWSER VISIBILE")
    print("="*50)
    
    # ISIN di test
    isin_test = "XS2173127957"
    url_test = f"https://www.borsaitaliana.it/borsa/cw-e-certificates/eurotlx/listino-ufficiale.html?isin={isin_test}&lang=it"
    
    # Configura browser VISIBILE
    options = Options()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    try:
        # Avvia browser
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        
        print(f"✅ Browser avviato")
        print(f"ISIN: {isin_test}")
        print(f"URL: {url_test}")
        
        input("\n🎯 Premere INVIO per aprire la pagina...")
        
        # Vai alla pagina
        driver.get(url_test)
        print("🌐 Pagina caricata")
        time.sleep(3)
        
        # Analizza la pagina
        print("\n🔍 ANALISI DELLA PAGINA:")
        print("-"*30)
        
        # 1. Titolo
        print(f"📝 Titolo: {driver.title}")
        
        # 2. Testo della pagina
        testo_pagina = driver.find_element(By.TAG_NAME, "body").text
        print(f"📄 Caratteri nella pagina: {len(testo_pagina)}")
        
        # 3. Cerca "Prezzo"
        if "Prezzo" in testo_pagina:
            print("✅ Trovata parola 'Prezzo'")
            
            # Trova le righe con "Prezzo"
            righe = testo_pagina.split('\n')
            for i, riga in enumerate(righe):
                if "Prezzo" in riga:
                    print(f"\n📌 Righe con 'Prezzo':")
                    print(f"   Riga {i}: {riga}")
                    
                    # Mostra righe vicine
                    for j in range(max(0, i-2), min(len(righe), i+3)):
                        print(f"   [{j}] {righe[j]}")
                    break
        else:
            print("❌ 'Prezzo' non trovato")
        
        # 4. Cerca con espressioni regolari
        print("\n🔎 Cerca con espressioni regolari:")
        patterns = [
            r'Prezzo di riferimento di chiusura[^\d]*([\d.,]+)',
            r'Prezzo[^\d]*([\d.,]+)',
            r'([\d.,]+)\s*€'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, testo_pagina)
            if matches:
                print(f"   Pattern '{pattern[:20]}...': Trovati {len(matches)} risultati")
                for match in matches[:3]:
                    print(f"     - {match}")
        
        print("\n🎓 ISTRUZIONI PER STUDENTI:")
        print("="*30)
        print("1. Guarda la pagina nel browser")
        print("2. Fai clic destro su 'Prezzo di riferimento di chiusura'")
        print("3. Scegli 'Ispeziona'")
        print("4. Copia XPath o CSS selector")
        print("5. Usa nel codice con find_element()")
        
        input("\nPremi INVIO per chiudere il browser...")
        
    except Exception as e:
        print(f"❌ Errore: {e}")
    finally:
        try:
            driver.quit()
            print("✅ Browser chiuso")
        except:
            pass

if __name__ == "__main__":
    test_singolo_isin()