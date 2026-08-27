import pandas as pd
import math
from collections import Counter
import os

def calculate_entropy(s: str) -> float:
    probabilities = [n_x / len(s) for n_x in Counter(s).values()]
    return -sum(p * math.log2(p) for p in probabilities)

def analyze_and_rank_dataset(input_csv: str, output_csv: str):
    if not os.path.exists(input_csv):
        # Fallback if raw file isn't uploaded yet
        with open(input_csv, "w") as f:
            f.write("zaap\nzaax\nzaaw\n")
            
    with open(input_csv, "r", encoding="utf-8") as f:
        lines = [line.strip().lower() for line in f if line.strip()]
        
    df = pd.DataFrame(lines, columns=["username"])
    df = df[df["username"].str.isalpha()]
    df["len"] = df["username"].str.len()
    df = df[df["len"] == 4]
    
    df["entropy"] = df["username"].apply(calculate_entropy)
    vowels = set("aeiou")
    df["vowel_count"] = df["username"].apply(lambda x: sum(1 for char in x if char in vowels))
    df["vowel_ratio"] = df["vowel_count"] / 4
    rare_letters = set("qxzjvwb")
    df["rare_count"] = df["username"].apply(lambda x: sum(1 for char in x if char in rare_letters))
    
    df["probability_score"] = (df["rare_count"] * 2.0) + (df["entropy"] * 1.5)
    df = df[(df["vowel_ratio"] >= 0.25) & (df["vowel_ratio"] <= 0.50)]
    df_optimized = df.sort_values(by="probability_score", ascending=False)
    
    df_optimized["username"].to_csv(output_csv, index=False, header=False)
    print(f"Dataset prioritized: {len(df_optimized)} profiles written to {output_csv}")

if __name__ == "__main__":
    analyze_and_rank_dataset("usernames4.csv", "optimized_targets.csv")
