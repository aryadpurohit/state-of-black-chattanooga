
import pandas as pd
from pathlib import Path

folders = [
    Path("data/raw/acs_2010"),
    Path("data/raw/acs_2019"),
    Path("data/raw/acs_2024"),
    Path("data/processed/acs_2024")
]

print("\nRAW ACS DATA INVENTORY")
print("=" * 65)

for folder in folders:

    print(f"\nFOLDER: {folder}")
    print("-" * 65)

    if not folder.exists():
        print("Folder does not exist.")
        continue

    files = sorted(folder.glob("*"))

    if not files:
        print("No files found.")
        continue

    for file in files:

        if file.is_file():
            print(f"\nFILE: {file.name}")

            if file.suffix.lower() == ".csv":
                try:
                    df = pd.read_csv(file, nrows=5)

                    print("Columns:")
                    print(list(df.columns))

                except Exception as error:
                    print("Could not read CSV:", error)

            else:
                print("File type:", file.suffix)

print("\nINVENTORY COMPLETE")
