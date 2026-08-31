import os
import requests
from bs4 import BeautifulSoup
import pandas as pd

FILMS = [
    {"title": "Iron Man", "url": "https://imsdb.com/scripts/Iron-Man.html"},
    {"title": "Avengers", "url": "https://imsdb.com/scripts/Avengers.html"}
]

def scrape_script(url):
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            return None
        soup = BeautifulSoup(response.text, 'html.parser')
        pre = soup.find('pre')
        return pre.get_text() if pre else None
    except Exception as e:
        print(f"Erreur : {e}")
        return None

def generate_fallback_data():
    print("Génération de données de test...")
    data = {"movie": [], "character": [], "dialogue": []}
    scenes = [
        ("Iron Man", "Tony Stark", "Je suis Iron Man."),
        ("Avengers", "Steve Rogers", "Ensemble, nous vaincrons."),
        ("Avengers", "Tony Stark", "Et moi, je suis Iron Man."),
        ("Avengers", "Thanos", "Je suis inévitable."),
    ]
    for movie, char, line in scenes:
        data["movie"].append(movie)
        data["character"].append(char)
        data["dialogue"].append(line)
    df = pd.DataFrame(data)
    os.makedirs("data/bronze", exist_ok=True)
    df.to_csv("data/bronze/dialogues_fallback.csv", index=False)
    print("✅ Données de test créées.")

if __name__ == "__main__":
    print("Scraping Marvel...")
    for film in FILMS:
        script = scrape_script(film["url"])
        if script:
            os.makedirs("data/bronze/raw_scripts", exist_ok=True)
            with open(f"data/bronze/raw_scripts/{film['title']}.txt", "w", encoding="utf-8") as f:
                f.write(script)
            print(f"✅ {film['title']} sauvegardé.")
        else:
            print(f"❌ Échec pour {film['title']}")

    if not os.path.exists("data/bronze/raw_scripts") or len(os.listdir("data/bronze/raw_scripts")) == 0:
        generate_fallback_data()
    else:
        print("✅ Bronze prêt !")
