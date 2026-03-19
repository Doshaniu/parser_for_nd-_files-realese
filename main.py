import re
import glob
from pathlib import Path

CARD_PATTERN = re.compile(r"-> 11~.*\d{6}_{6}\d{4}.*~~BDF  CAA~.*SQ")

PATH_TO_FILE = glob.glob("*.ndc")
PATH_TO_SAVE_RES = "output_data/result"


def get_log_file(input_path: str, output_path: str):
    count = 0
    with open(input_path, "r", encoding="cp866") as f_in, \
        open(output_path, "w", encoding="cp866") as f_out: 
        for line in f_in:
            if CARD_PATTERN.search(line):
                count += 1
                f_out.write(line)
    print(f"Анализ завершён. Найдено строк {count}.")

if __name__ == "__main__":
    Path(PATH_TO_SAVE_RES).parent.mkdir(exist_ok=True)
    get_log_file(PATH_TO_FILE[0], PATH_TO_SAVE_RES)