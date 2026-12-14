import os
import time
from functools import reduce
import requests
import pandas as pd

BASE_URL = "https://bdl.stat.gov.pl/api/v1"

# Словарь показателей: ID в GUS -> имя колонки в итоговой таблице
VARIABLES = {
    64428: "avg_wage_pln",           # Средняя зарплата брутто (PLN)
    64429: "relative_wage_pct",      # Зарплата в % от средней по стране
    453193: "net_migration_per_1k",  # Чистая миграция на 1000 жителей
    60559: "pop_density_km2"         # Плотность населения (чел/км2)
}

# Словарь кодов воеводств по первым 4 цифрам unit_id в системе TERYT/GUS
VOIVODESHIP_MAP = {
    "0112": "Małopolskie",
    "0124": "Śląskie",
    "0208": "Lubuskie",
    "0230": "Wielkopolskie",
    "0232": "Zachodniopomorskie",
    "0302": "Dolnośląskie",
    "0316": "Opolskie",
    "0404": "Kujawsko-Pomorskie",
    "0422": "Pomorskie",
    "0428": "Warmińsko-Mazurskie",
    "0510": "Łódzkie",
    "0526": "Świętokrzyskie",
    "0606": "Lubelskie",
    "0618": "Podkarpackie",
    "0620": "Podlaskie",
    "0714": "Mazowieckie"
}


def fetch_variable_data(var_id: int, col_name: str, unit_level: int = 5) -> pd.DataFrame:
    """Скачивает все страницы данных по одной переменной из GUS BDL API."""
    url = f"{BASE_URL}/data/by-variable/{var_id}"
    page = 0
    rows = []

    while True:
        params = {
            "unit-level": unit_level,
            "lang": "en",
            "format": "json",
            "page-size": 100,
            "page": page
        }
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        results = data.get("results", [])
        if not results:
            break

        for unit in results:
            unit_id = unit["id"]
            unit_name = unit["name"]
            for entry in unit.get("values", []):
                rows.append({
                    "unit_id": unit_id,
                    "region_name": unit_name,
                    "year": int(entry["year"]),
                    col_name: entry["val"]
                })

        print(f"[{col_name}] Страница {page} загружена (строк: {len(rows)})")
        page += 1
        time.sleep(0.3)

    return pd.DataFrame(rows)


def run_etl():
    print("Запуск ETL-пайплайна GUS BDL...\n")
    dfs = []

    # 1. Extract: скачиваем каждый показатель в отдельный DataFrame
    for var_id, col_name in VARIABLES.items():
        df_var = fetch_variable_data(var_id, col_name)
        dfs.append(df_var)
        print()

    # 2. Transform: объединяем все таблицы по ключу (unit_id, region_name, year)
    df_merged = reduce(
        lambda left, right: pd.merge(left, right, on=["unit_id", "region_name", "year"], how="outer"),
        dfs
    )

    # Добавляем название воеводства по первым 4 символам unit_id
    df_merged["voivodeship"] = df_merged["unit_id"].str[:4].map(VOIVODESHIP_MAP).fillna("Other")

    # Сортируем по региону и году
    df_merged = df_merged.sort_values(["voivodeship", "region_name", "year"]).reset_index(drop=True)

    # 3. Load: сохраняем результат в папку data/
    os.makedirs("data", exist_ok=True)
    output_path = "data/gus_powiats.csv"
    df_merged.to_csv(output_path, index=False)

    print(f"Готово! Данные сохранены в {output_path}")
    print(f"Размер итоговой таблицы: {df_merged.shape[0]} строк, {df_merged.shape[1]} столбцов")
    print(f"Доступные годы: {sorted(df_merged['year'].unique())}")
    print("\nПример данных (последний доступный год):")
    latest_year = df_merged["year"].max()
    print(df_merged[df_merged["year"] == latest_year].head(10))


if __name__ == "__main__":
    run_etl()