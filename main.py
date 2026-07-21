import tempfile
import zipfile
from pathlib import Path

import pandas as pd
import rarfile
from datetime import datetime
from constants import IN_PATTERN, OUT_PATTERN, WINRAR_PATH

rarfile.UNRAR_TOOL = WINRAR_PATH


def get_log_file(nds_lines: list[str]):
    in_counter, out_counter = 0, 0
    for line in nds_lines:
        if IN_PATTERN.search(line):
            in_counter += 1
        if OUT_PATTERN.search(line):
            out_counter += 1
    return in_counter, out_counter


def open_rar_file(input_rar_path: Path) -> list[str] | None:
    with rarfile.RarFile(input_rar_path, "r") as r:
        files = r.namelist()
        for file in files:
            if file.endswith(".ndc"):
                nds_file = file
            else:
                continue
            data = r.read(nds_file)
            data = data.decode("cp866")
            splitlines_data = data.splitlines()
            return splitlines_data
        return None


def collect_results(folder_path: Path):
    results = []
    for rar_path in folder_path.glob("*.rar"):
        device = rar_path.name.split("_")[0]
        lines = open_rar_file(rar_path)
        if lines is None:
            results.append(
                {
                    "Номер УС": device,
                    "Запросы": None,
                    "Ответы": None,
                    "Примечание": "Нет файла .NDC",
                }
            )
            continue
        in_counter, out_counter = get_log_file(lines)
        results.append(
            {
                "Номер УС": device,
                "Запросы": in_counter,
                "Ответы": out_counter,
                "Примечание": "",
            }
        )
    return results


def run(zip_path: Path):
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(zip_path) as z:
            z.extractall(tmp)
        results = collect_results(Path(tmp))2
    str_date = zip_path.stem.split("_")[-1]
    date = datetime.strptime(str_date, "%d%m%Y")
    good_date = datetime.strftime(date, "%Y-%m-%d")
    df = pd.DataFrame(results)
    df.to_excel(f"results_{good_date}.xlsx", index=False)


if __name__ == "__main__":
    run(
        zip_path=next(Path("test_data/").glob("*.zip")),
    )
