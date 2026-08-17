import json
import pandas as pd

with open("data/exercises.json", "r", encoding="utf-8") as f:
    data = json.load(f)

df = pd.DataFrame(data)

# Top categories by exercise count
print(df["category"].value_counts().head(10))

# All barbell exercises targeting upper legs
barbell_quads = df[(df["equipment"] == "barbell") & (df["category"] == "upper legs")]

#for i in range(len(barbell_quads)):
import os

print(f"range {len(barbell_quads)}")

for i in range(len(barbell_quads)):
    row = barbell_quads.iloc[i]
    print(f"--- {i+1}/{len(barbell_quads)} ---")
    print("Id:", row["id"])
    print("Name:", row["name"])
    print("Category:", row["category"])
    print("Body_part:", row["body_part"])
    print("Equipment:", row["equipment"])
    print("Instruction_steps[zh]:", row["instruction_steps"]["zh"])
    print("Muscle_group:", row["muscle_group"])
    print("Secondary_muscles:", row["secondary_muscles"])
    print("Target:", row["target"])
    print("Media_id:", row["media_id"])
    print("Image:", row["image"])
    print("Gif_url:", row["gif_url"])
    print("Attribution:", row["attribution"])
    print("Created_at:", row["created_at"])



#    gif_path = os.path.join(os.path.dirname(__file__), row["gif_url"])
#    os.startfile(gif_path)

#    print()



