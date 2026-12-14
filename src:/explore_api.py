# import requests

# # 1. Адрес эндпоинта (раздела API), где лежат все темы статистики GUS
# url = "https://bdl.stat.gov.pl/api/v1/subjects"

# # 2. Параметры запроса: просим отдать названия на английском и в формате JSON
# params = {
#     "lang": "en",
#     "format": "json"
# }

# # 3. Отправляем GET-запрос на сервер GUS
# response = requests.get(url, params=params)

# # 4. Проверяем, успешно ли ответил сервер (код 200 = всё отлично)
# print("Статус ответа:", response.status_code)

# # 5. Превращаем ответ сервера из формата JSON в обычный словарь Python
# data = response.json()

# # 6. Смотрим, какие главные ключи есть в этом словаре
# print("Ключи в ответе:", data.keys())

# # 7. Достаем список тем (он лежит под ключом 'results') и выводим первые 10
# print("\nПервые 10 тем в базе GUS:")
# for item in data["results"][:10]:
#     print(f"ID: {item['id']} | Название: {item['name']}")

# import requests

# url = "https://bdl.stat.gov.pl/api/v1/variables/search"

# # Проверим поиск по медианной зарплате на английском и польском
# queries = [
#     {"name": "median", "lang": "en"},
#     {"name": "mediana", "lang": "pl"},
#     {"name": "wynagrodzeń", "lang": "pl"}
# ]

# for q in queries:
#     print(f"=== Поиск: '{q['name']}' (язык: {q['lang']}) ===")
#     params = {
#         "name": q["name"],
#         "lang": q["lang"],
#         "format": "json",
#         "page-size": 15
#     }
#     response = requests.get(url, params=params)
#     data = response.json()
#     print(f"Найдено всего: {data.get('totalRecords', 0)}")
    
#     for item in data.get("results", []):
#         var_id = item.get("id")
#         n1 = item.get("n1", "")
#         n2 = item.get("n2", "")
#         unit = item.get("measureUnitName", "")
#         level = item.get("level", "")
#         print(f"ID: {var_id} | {n1} ({n2}) | Ед.: {unit} | Уровень: {level}")
#     print()

import requests

# 1. Узнаем subjectId у нашего уже найденного показателя зарплат (64429)
var_info = requests.get("https://bdl.stat.gov.pl/api/v1/variables/64429", params={"lang": "en", "format": "json"}).json()
subject_id = var_info["subjectId"]
print("Раздел (subjectId):", subject_id, "\n")

# 2. Выводим все переменные из этого раздела
url = "https://bdl.stat.gov.pl/api/v1/variables"
params = {
    "subject-id": subject_id,
    "lang": "en",
    "format": "json",
    "page-size": 50
}

response = requests.get(url, params=params)
for item in response.json().get("results", []):
    print(f"ID: {item['id']} | {item.get('n1', '')} ({item.get('n2', '')}) | Ед.: {item['measureUnitName']} | Уровень: {item['level']}")