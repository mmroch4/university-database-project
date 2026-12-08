import pandas

from seed.sql import generate_seed

DATASET_PATH = "dataset.xlsx"
SEED_FILE_PATH = "src/database/seed.sql"


def convert_dataset_to_seed_file():
    data = pandas.read_excel(DATASET_PATH)

    with open(SEED_FILE_PATH, "w") as f:
        content = "BEGIN TRANSACTION;\n\n"

        content += generate_seed(data)

        content += "\n\nCOMMIT;\n"

        f.write(content)

    print("✅ Converted dataset into seed file.")


convert_dataset_to_seed_file()
