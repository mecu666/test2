import pandas as pd

# header=1 oznacza: "weź nagłówki z drugiego wiersza (indeks 1)"
# 1. Wczytanie pliku (to jest Twoje "serce" kodu)
df = pd.read_csv('projekt programowanie - Arkusz1.csv', sep=',', header=1)
if 'Unnamed: 0' in df.columns:
    df = df.drop(columns=['Unnamed: 0'])


# Sprawdzamy wynik
print(df.head())
print(df.columns.tolist())

print("--- Pierwsze 5 wierszy danych ---")
print(df.head())

print("\n--- Poprawne nazwy kolumn ---")
print(df.columns.tolist())

def znajdz_miasto(nazwa):
    # Szukamy w kolumnie 'City' miasta, które wpisaliśmy
    wynik = df[df['City'] == nazwa]
    
    if not wynik.empty:
        print(f"\n--- Dane dla miasta: {nazwa} ---")
        # Wyświetlamy tylko potrzebne kolumny
        print(wynik[['City', 'Cost of Living Index']])
    else:
        print(f"\nNie znaleziono miasta: {nazwa}")


def porownaj_miasta(miasto1, miasto2):
    # Wyciągamy dane dla obu miast
    dane1 = df[df['City'] == miasto1]
    dane2 = df[df['City'] == miasto2]

    if not dane1.empty and not dane2.empty:
        index1 = dane1['Cost of Living Index'].values[0]
        index2 = dane2['Cost of Living Index'].values[0]

        # Obliczamy różnicę procentową
        roznica = ((index1 - index2) / index2) * 100

        print(f"\n--- Porównanie: {miasto1} vs {miasto2} ---")
        print(f"{miasto1}: {index1}")
        print(f"{miasto2}: {index2}")
        
        if roznica > 0:
            print(f"Wynik: {miasto1} jest o {abs(roznica):.2f}% DROŻSZE niż {miasto2}")
        else:
            print(f"Wynik: {miasto1} jest o {abs(roznica):.2f}% TAŃSZE niż {miasto2}")
    else:
        print("\nBłąd: Nie znaleziono jednego z miast. Sprawdź pisownię!")

# TEST: Porównajmy Warszawę z Zurychem (sprawdź w pliku dokładną nazwę Warszawy, prawdopodobnie 'Warsaw, Poland')
porownaj_miasta('Lugano, Switzerland', 'Copenhagen, Denmark')


# Wywołanie funkcji dla testu
znajdz_miasto('Zurich, Switzerland')

# 1. Obliczmy średni koszt życia dla wszystkich miast w bazie
srednia = df['Cost of Living Index'].mean()
print(f"Średni koszt życia na świecie w tej bazie to: {srednia:.2f}")

# 2. Znajdźmy TOP 5 najtańszych miast
# Sortujemy od najmniejszego indeksu do największego
najtansze = df.sort_values(by='Cost of Living Index')

print("\n--- TOP 5 najtańszych miast ---")
print(najtansze[['City', 'Cost of Living Index']].head(5))

def przelicz_budzet(miasto_docelowe, budzet_pln, miasto_bazowe='Warsaw, Poland'):
    # Pobieramy dane dla obu miast
    dane_baza = df[df['City'] == miasto_bazowe]
    dane_cel = df[df['City'] == miasto_docelowe]

    if not dane_baza.empty and not dane_cel.empty:
        idx_baza = dane_baza['Cost of Living Index'].values[0]
        idx_cel = dane_cel['Cost of Living Index'].values[0]

        # Wzór na siłę nabywczą:
        # (Budżet * Koszt w bazie) / Koszt w celu
        wartosc_lokalna = (budzet_pln * idx_baza) / idx_cel

        print(f"\n--- KALKULATOR BUDŻETU ---")
        print(f"Twój budżet w {miasto_bazowe}: {budzet_pln} PLN")
        print(f"W {miasto_docelowe} ten budżet jest wart tyle, co: {wartosc_lokalna:.2f} PLN")
        
        roznica = wartosc_lokalna - budzet_pln
        if roznica > 0:
            print(f"Zyskujesz: {roznica:.2f} PLN (masz więcej pieniędzy na życie!)")
        else:
            print(f"Tracisz: {abs(roznica):.2f} PLN (życie tam jest droższe!)")
    else:
        print("\nBłąd: Nie znaleziono miast do przeliczenia.")

# TESTUJEMY!
przelicz_budzet('Zurich, Switzerland', 5000)
przelicz_budzet('Coimbatore, India', 5000)

# 2. Prosty przelicznik walut
def pobierz_kurs(waluta):
    kursy = {
        'PLN': 1.0,
        'EUR': 4.32,
        'USD': 4.05,
        'CHF': 4.55,
        'GBP': 5.10,
        'INR': 0.048,   # Indie
        'THB': 0.11,    # Tajlandia
        'IDR': 0.00026, # Indonezja (tu są tysiące!)
        'CZK': 0.17,    # Czechy
        'HUF': 0.011,   # Węgry
        'BGN': 2.21     # Bułgaria
    }
    return kursy.get(waluta, 1.0)

def nomad_survival(miasto_docelowe, budzet_pln, waluta_lokalna='EUR'):
    # Szukamy danych dla miasta docelowego i dla Warszawy (jako bazy)
    dane_cel = df[df['City'] == miasto_docelowe]
    dane_waw = df[df['City'] == 'Warsaw, Poland']
    
    if not dane_cel.empty and not dane_waw.empty:
        idx_cel = dane_cel['Cost of Living Index'].values[0]
        idx_waw = dane_waw['Cost of Living Index'].values[0]
        
        # 1. PRZELICZNIK WALUT (fizyczna gotówka w ręku)
        kurs = pobierz_kurs(waluta_lokalna)
        kwota_lokalna = budzet_pln / kurs

        # 2. SIŁA NABYWCZA (to, o co prosisz - "ile to warte w PLN")
        # Wzór: (Budżet * Koszt w Warszawie) / Koszt w Celu
        sila_nabywcza_pln = (budzet_pln * idx_waw) / idx_cel

        # 3. CZAS PRZEŻYCIA
        koszt_dzienny_pln = (idx_cel / 100) * 250
        liczba_dni = budzet_pln / koszt_dzienny_pln

        print(f"\n--- RAPORT NOMADA: {miasto_docelowe} ---")
        print(f"Twój budżet: {budzet_pln} PLN")
        print(f"W lokalnej walucie ({waluta_lokalna}) otrzymasz: {kwota_lokalna:.2f}")
        
        print(f"\n--- ANALIZA MOCY TWOICH PIENIĘDZY ---")
        print(f"Twoje {budzet_pln} PLN kupi tam tyle produktów i usług,")
        print(f"co {sila_nabywcza_pln:.2f} PLN w Warszawie! 🚀")
        
        print(f"\n--- CZAS PRZEŻYCIA ---")
        print(f"Szacowany koszt dzienny: {koszt_dzienny_pln:.2f} PLN")
        print(f"Wytrzymasz tam ok.: {int(liczba_dni)} dni")
    else:
        print(f"Nie znaleziono danych dla miasta.")

# 4. TESTY - WYWOŁANIE FUNKCJI
print("Uruchamiam analizę...")
nomad_survival('Zurich, Switzerland', 5000, 'CHF')
nomad_survival('Coimbatore, India', 5000, 'INR')
nomad_survival('Warsaw, Poland', 5000, 'PLN')
