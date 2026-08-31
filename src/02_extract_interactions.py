import os
import re
import pandas as pd
from collections import defaultdict

RAW_DIR = "data/bronze/raw_scripts/"
OUTPUT_DIR = "data/silver/"
os.makedirs(OUTPUT_DIR, exist_ok=True)

ALIAS = {
    "Tony Stark": "Iron Man",
    "Steve Rogers": "Captain America",
    "Thor Odinson": "Thor",
    "Natasha Romanoff": "Black Widow",
    "Bruce Banner": "Hulk",
    "Thanos": "Thanos",
    "Peter Parker": "Spider-Man",
    "Stephen Strange": "Doctor Strange",
}

def clean_name(name):
    name = re.sub(r'[^a-zA-Z ]', '', name).strip()
    return ALIAS.get(name, name)

def extract_characters_and_dialogues(text):
    lines = text.split('\n')
    current_char = None
    dialogues = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        match = re.match(r'^([A-Z][A-Z ]+)[:]', line)
        if match:
            current_char = clean_name(match.group(1))
            dialogue = line[match.end():].strip()
            if dialogue:
                dialogues.append((current_char, dialogue))
        elif current_char:
            dialogues.append((current_char, line))
    return dialogues

def build_interactions(dialogues):
    interactions = defaultdict(int)
    window = []
    for char, _ in dialogues:
        if char is None or char == "":
            continue
        window.append(char)
        if len(window) > 5:
            window.pop(0)
        for other in window[:-1]:
            if other != char:
                pair = tuple(sorted([char, other]))
                interactions[pair] += 1
    return interactions

all_interactions = []

if os.path.exists(RAW_DIR):
    for filename in os.listdir(RAW_DIR):
        if filename.endswith(".txt"):
            print(f"Traitement de {filename}...")
            with open(os.path.join(RAW_DIR, filename), "r", encoding="utf-8") as f:
                text = f.read()
            dialogues = extract_characters_and_dialogues(text)
            interactions = build_interactions(dialogues)
            for (char1, char2), weight in interactions.items():
                all_interactions.append({
                    "character_1": char1,
                    "character_2": char2,
                    "weight": weight,
                    "movie": filename.replace(".txt", "")
                })

if not all_interactions:
    print("Aucun script trouvé, utilisation du fallback CSV...")
    fallback = pd.read_csv("data/bronze/dialogues_fallback.csv")
    char_list = fallback['character'].unique()
    for i in range(len(char_list)):
        for j in range(i+1, len(char_list)):
            all_interactions.append({
                "character_1": char_list[i],
                "character_2": char_list[j],
                "weight": 1,
                "movie": "fallback"
            })

df = pd.DataFrame(all_interactions)
df.to_parquet(os.path.join(OUTPUT_DIR, "interactions.parquet"), index=False)
print(f"✅ {len(df)} interactions sauvegardées dans {OUTPUT_DIR}")
