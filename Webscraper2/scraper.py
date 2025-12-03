# scraper.py
import requests
from bs4 import BeautifulSoup
import time
import re
from datetime import datetime

class BorsaItalianaScraper:
    def __init__(self, timeout=10, delay=1):
        self.timeout = timeout
        self.delay = delay
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
    def scrape_page(self, url, isin):
        """
        Esegue scraping della pagina della Borsa Italiana
        
        Args:
            url (str): URL della pagina
            isin (str): Codice ISIN del certificato
        
        Returns:
            dict: Dati estratti dalla pagina
        """
        try:
            # 1. Fai la richiesta HTTP
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()  # Solleva eccezione per errori HTTP
            
            # 2. Parsing HTML
            soup = BeautifulSoup(response.content, 'lxml')
            
            # 3. Estrai i dati (QUESTI SELECTOR VANNO ADATTATI!)
            dati_estratti = self._extract_data(soup, isin)
            
            return dati_estratti
            
        except requests.RequestException as e:
            print(f"Errore di rete per {isin}: {e}")
            return None
        except Exception as e:
            print(f"Errore generico per {isin}: {e}")
            return None
    
    def _extract_data(self, soup, isin):
        """
        Estrae i dati specifici dalla pagina HTML
        
        NOTA: DEVI ADATTARE QUESTI SELECTOR INSPEZIONANDO LA PAGINA!
        """
        dati = {}
        
        try:
            # ESEMPIO: cerca il prezzo (adatta il selector)
            # Puoi usare: soup.find(), soup.select(), soup.select_one()
            
            # Metodo 1: Cerca per classi CSS (esempio)
            prezzo_element = soup.select_one('.price-class')  # DA MODIFICARE
            if prezzo_element:
                dati['prezzo'] = prezzo_element.text.strip()
            
            # Metodo 2: Cerca per testo
            # Cerca elementi che contengono testo specifico
            for element in soup.find_all(['span', 'div', 'td']):
                text = element.text.lower()
                if 'prezzo' in text or 'price' in text:
                    # Prova a trovare il valore vicino
                    valore = self._find_nearby_value(element)
                    if valore:
                        dati['prezzo'] = valore
                        break
            
            # Metodo 3: Estrai tutto il testo e cerca pattern
            all_text = soup.get_text()
            
            # Cerca pattern per prezzo (es: 123,45 €)
            price_pattern = r'(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)\s*[€$£]?'
            prices = re.findall(price_pattern, all_text)
            if prices:
                dati['prezzo_trovato'] = prices[0]
            
            # Estrai titolo della pagina
            title = soup.title.text if soup.title else ''
            dati['titolo_pagina'] = title
            
            # Estrai data di scraping
            dati['data_scraping'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Per debug: salva HTML della pagina
            self._save_html_for_debug(soup, isin)
            
        except Exception as e:
            print(f"Errore nell'estrazione dati per {isin}: {e}")
        
        return dati
    
    def _find_nearby_value(self, element):
        """Trova valori numerici vicini a un elemento"""
        # Cerca nel prossimo sibling
        next_sibling = element.find_next_sibling()
        if next_sibling:
            text = next_sibling.text.strip()
            # Cerca numeri
            numbers = re.findall(r'\d+[\.,]\d+', text)
            if numbers:
                return numbers[0]
        
        # Cerca nel parent
        parent = element.parent
        if parent:
            text = parent.text.strip()
            numbers = re.findall(r'\d+[\.,]\d+', text)
            if numbers:
                return numbers[0]
        
        return None
    
    def _save_html_for_debug(self, soup, isin):
        """Salva l'HTML per debug e analisi"""
        try:
            filename = f"debug_{isin}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(soup.prettify())
        except:
            pass  # Ignora errori di salvataggio debug
    
    def test_selectors(self, url):
        """
        Funzione di test per trovare i selettori corretti
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            soup = BeautifulSoup(response.content, 'lxml')
            
            print("=" * 60)
            print("🔍 TEST SELEZIONATORI HTML")
            print("=" * 60)
            
            # 1. Mostra titolo
            print(f"Titolo pagina: {soup.title.text if soup.title else 'Nessun titolo'}")
            
            # 2. Cerca tutti gli elementi con classi che contengono 'price'
            print("\nElementi con classi contenenti 'price':")
            for elem in soup.find_all(class_=re.compile('price', re.I)):
                print(f"  Classe: {elem.get('class')}")
                print(f"  Testo: {elem.text.strip()[:100]}...")
                print()
            
            # 3. Cerca tabelle
            print("\nTrovate", len(soup.find_all('table')), "tabelle")
            
            # 4. Salva HTML completo per analisi
            with open('debug_page.html', 'w', encoding='utf-8') as f:
                f.write(soup.prettify())
            print("\n✅ HTML salvato in 'debug_page.html' per analisi")
            
        except Exception as e:
            print(f"Errore nel test: {e}")