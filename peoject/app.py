from flask import Flask, render_template, jsonify
import requests
from bs4 import BeautifulSoup
import sys 
from flask_cors import CORS 
# ...

app = Flask(__name__)

LOGIN_URL = "https://kalys.bolotbekov.kg/accounts/login/"
TASKS_URL = "https://kalys.bolotbekov.kg/tasks/"

CORS(app)

USERNAME = "Arsen"
PASSWORD = "ksyuaks08"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,/;q=0.8",
}


def get_session():
    session = requests.Session()
    
    # 1. GET для получения CSRF-токена
    try:
        login_page = session.get(LOGIN_URL, headers=HEADERS)
        soup = BeautifulSoup(login_page.text, "html.parser")
        csrf = soup.find("input", {"name": "csrfmiddlewaretoken"})["value"]
    except Exception as e:
        print(f"Ошибка при получении CSRF-токена: {e}", file=sys.stderr)
        return None 

    # ИЗМЕНЕНИЕ 1: Возвращаем поле "next" и указываем путь к задачам
    payload = {
        "csrfmiddlewaretoken": csrf,
        "username": USERNAME,
        "password": PASSWORD,
        "next": "/tasks/"  # <--- Теперь явно указываем путь задач
    }

    # 2. POST для логина
    login_headers = HEADERS.copy()
    login_headers["Referer"] = LOGIN_URL 

    # ИЗМЕНЕНИЕ 2: Возвращаем allow_redirects=True
    r = session.post(LOGIN_URL, data=payload, headers=login_headers, allow_redirects=True)
    
    # === НАЧАЛО ОТЛАДОЧНОГО КОДА ===
    print(f"\n--- АВТОРИЗАЦИЯ LOG: {USERNAME} ---", file=sys.stderr)
    print(f"URL после POST: {r.url}", file=sys.stderr)
    print(f"Статус-код: {r.status_code}", file=sys.stderr)
    print(f"Cookies: {session.cookies.get_dict()}", file=sys.stderr)
    print(f"--- КОНЕЦ LOG ---\n", file=sys.stderr)
    # === КОНЕЦ ОТЛАДОЧНОГО КОДА ===
    
    # Проверка успешности логина: если мы все еще на странице логина, значит, ошибка.
    if LOGIN_URL in r.url:
        print(f"!!! ОШИБКА АВТОРИЗАЦИИ: Сервер вернул страницу логина. Проверьте логин/пароль. !!!", file=sys.stderr)
        return None
        
    # Если мы не на странице логина, значит, все хорошо.
    return session


def fetch_tasks(solved_only=False):
    """Общая функция для получения задач"""
    session = get_session()
    
    if session is None:
        return []

    r = session.get(TASKS_URL, headers=HEADERS) 
    
    if LOGIN_URL in r.url:
        print("Ошибка: Сессия невалидна при запросе задач.", file=sys.stderr)
        return []

    soup = BeautifulSoup(r.text, "html.parser")

    tasks = []
    
    task_links = soup.select("table tr td a") 
    
    if not task_links:
        print("!!! НЕУДАЧА ПАРСИНГА: Не найдены ссылки в таблице !!!", file=sys.stderr)
        return []

    for link in task_links:
        title = link.text.strip()
        
        # Строгая фильтрация по тексту (исключаем кнопки)
        if not title or len(title) < 3 or title.lower() in ("отправить", "решение", "отправить решение", "вход", "выйти"):
            continue

        # --- НОВАЯ КЛЮЧЕВАЯ ПРОВЕРКА: Ищем встроенный стиль "color: green" ---
        
        link_style = link.get('style', '') # Получаем содержимое атрибута style
        is_solved = False
        
        if 'color: green' in link_style.lower():
            is_solved = True
        
        # --- Конец проверки статуса ---
        
        if solved_only and not is_solved:
            continue

        tasks.append({
            "title": title,
            "solved": is_solved
        })
        
    # УНИКАЛИЗАЦИЯ
    unique_tasks = []
    seen_titles = set()
    for task in tasks:
        if task['title'] not in seen_titles:
            unique_tasks.append(task)
            seen_titles.add(task['title'])
            
    print(f"\n--- ПАРСИНГ УСПЕШЕН (ФИНАЛЬНЫЙ) ---", file=sys.stderr)
    print(f"Найдено уникальных задач: {len(unique_tasks)}", file=sys.stderr)
    print(f"--- КОНЕЦ LOG ---\n", file=sys.stderr)
            
    return unique_tasks

# app.py

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/tasks", strict_slashes=False)  # <--- ИСПРАВЛЕНО
def tasks():
    return jsonify(fetch_tasks(solved_only=False))


@app.route("/api/solved", strict_slashes=False) # <--- ИСПРАВЛЕНО
def solved():
    return jsonify(fetch_tasks(solved_only=True))

# ... (остальной код)
if __name__ == "__main__":
    app.run(debug=True)