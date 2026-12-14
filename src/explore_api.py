import requests

# 1. Адрес эндпоинта (раздела API), где лежат все темы статистики GUS
url = "https://bdl.stat.gov.pl/api/v1/subjects"

# 2. Параметры запроса: просим отдать названия на английском и в формате JSON
params = {
    "lang": "en",
    "format": "json"
}

# 3. Отправляем GET-запрос на сервер GUS
response = requests.get(url, params=params)

# 4. Проверяем, успешно ли ответил сервер (код 200 = всё отлично)
print("Статус ответа:", response.status_code)

# 5. Превращаем ответ сервера из формата JSON в обычный словарь Python
data = response.json()

# 6. Смотрим, какие главные ключи есть в этом словаре
print("Ключи в ответе:", data.keys())

# 7. Достаем список тем (он лежит под ключом 'results') и выводим первые 10
print("\nПервые 10 тем в базе GUS:")
for item in data["results"][:10]:
    print(f"ID: {item['id']} | Название: {item['name']}")