import csv
import re

#fisiere de intrare si iesire
input_file = "../data/cuvinte.csv"
output_file = "../results/rezultate.csv"
dictionary_file = "../data/dictionar.csv"

letters = "AĂÂBCDEFGHIÎJKLMNOPQRSȘTȚUVWXYZ"

#functie pentru incarcarea dictionarului
def load_dictionary(path):
    words = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            w = line.strip()
            if w:
                words.append(w)
    return words

#functie pentru citirea si validarea inputului din CSV-ul cu jocuri
def citeste_si_valideaza_input(path):
    jocuri = []
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=1):
            #citirea campurilor si eliminarea spatiilor
            game_id = (row.get("game_id") or "").strip()
            pattern = (row.get("pattern_initial") or "").strip()
            target = (row.get("cuvant_tinta") or "").strip()

            #validarea campurilor obligatorii
            if not game_id or not pattern or not target:
                print(f"[Eroare] Linie {idx}: câmpuri lipsă ({game_id}, {pattern}, {target}) — omisă.")
                continue
            #validarea lungimii pattern vs cuvant tinta
            if len(pattern) != len(target):
                print(f"[Eroare] Linie {idx}: lungimi diferite pattern/țintă — omisă.")
                continue
            #adauga jocul valid in lista
            jocuri.append((game_id, pattern.upper(), target.upper()))
    return jocuri

#transforma pattern-ul cu '*' intr-un regex valid
def pattern_to_regex(pattern):
    #transforma '*' in '.' (orice litera) si adauga ^$ pentru potrivire exacta
    return "^" + pattern.replace("*", ".") + "$"

#functie care alege cea mai frecventa litera neghicita din lista de candidati
def best_letter(candidates, guessed):
    freq = {}
    for w in candidates:
        for ch in set(w):       #folosim set pentru a nu numara duplicatele dintr-un cuvant
            if ch not in guessed:
                freq[ch] = freq.get(ch, 0) + 1
    if not freq:                #daca nu mai exista litere neghicite
        return None
    return max(freq, key=freq.get)      #returneaza litera cu cea mai mare frecventa

#functie principala de rezolvare a unui joc
def solver(pattern_initial, target, dictionary):
    progres = list(pattern_initial)
    incercari = 0
    secventa = []
    ghicite = set(c for c in progres if c != "*")

    #filtram dictionarul pentru cuvinte cu lungimea potrivita
    dict_len = [w for w in dictionary if len(w) == len(progres)]

    while "*" in progres:
        regex = re.compile(pattern_to_regex("".join(progres)))      #pattern curent transformat in regex
        #alegem candidatii care se potrivesc pattern-ului
        candidates = [w for w in dict_len if regex.match(w)]
        #alegem cea mai buna litera de ghicit
        litera = best_letter(candidates, ghicite)
        if litera is None:      #daca nu mai avem litere de ghicit
            break
        secventa.append(litera)     #adaugam litera in secventa de încercari
        incercari += 1
        ghicite.add(litera)         #marcam litera ca ghicita
        #actualizam progresul in pattern cu litera ghicita
        for i, c in enumerate(target):
            if c == litera:
                progres[i] = litera

    cuvant_gasit = "".join(progres)
    status = "OK" if cuvant_gasit == target else "FAIL"
    return incercari, cuvant_gasit, status, secventa

def main():
    #incarca dictionarul
    dictionary = load_dictionary(dictionary_file)
    print(f"Dicționar încărcat: {len(dictionary)} cuvinte")

    #citeste si valideaza jocurile
    jocuri = citeste_si_valideaza_input(input_file)
    rezultate = []
    total_incercari_globale = 0

    #rezolva fiecare joc
    for game_id, pattern, target in jocuri:
        incercari, cuvant_gasit, status, secventa = solver(pattern, target, dictionary)
        total_incercari_globale += incercari
        #salveaza rezultatele
        rezultate.append({
            "game_id": game_id,
            "total_incercari": incercari,
            "cuvant_gasit": cuvant_gasit,
            "status": status,
            "secventa_incercari": " ".join(secventa)
        })

    #scrie rezultatele in fisierul csv
    with open(output_file, "w", newline="", encoding="utf-8") as f:
        f.write("game_id,total_incercari,cuvant_gasit,status,secventa_incercari\n")
        for r in rezultate:
            line = f"{r['game_id']},{r['total_incercari']},{r['cuvant_gasit']},{r['status']},{r['secventa_incercari']}\n"
            f.write(line)

    #statistici finale
    print(f"\nAu fost rezolvate {len(rezultate)} jocuri valide.")
    print(f"Total încercări: {total_incercari_globale}")
    if total_incercari_globale >= 1200:
        print("[Avertisment] Total încercări depăşeşte limita (<1200).")
    else:
        print("[OK] Performanţă în limitele cerinţei (<1200).")

if __name__ == "__main__":
    main()

