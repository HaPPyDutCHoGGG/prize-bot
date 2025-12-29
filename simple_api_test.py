import sys
import requests
import json
from pprint import pprint

def test_api(base_url):
    """Протестировать все эндпоинты API"""
    print(f"🔗 Тестирование API: {base_url}")
    print("=" * 60)
    
    # 1. Проверка доступности
    try:
        response = requests.get(f"{base_url}/")
        print(f"✅ Главная страница: {response.status_code}")
        print(f"   Ответ: {response.json()}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return
    
    print()
    
    # 2. Получить список пользователей
    print("📋 Тест: Получить список пользователей")
    response = requests.get(f"{base_url}/users/")
    print(f"   Статус: {response.status_code}")
    if response.status_code == 200:
        users = response.json()
        print(f"   Найдено пользователей: {len(users)}")
        for user in users:  
            print(f"     • {user.get('name')} ({user.get('email')})")
    else:
        print(f"   Ошибка: {response.text}")
    print()
    
    # 3. Получить список призов
    print("🎁 Тест: Получить список призов")
    response = requests.get(f"{base_url}/prizes/")
    print(f"   Статус: {response.status_code}")
    if response.status_code == 200:
        prizes = response.json()
        print(f"   Найдено призов: {len(prizes)}")
        for prize in prizes:
            print(f"     • {prize.get('name')} (количество: {prize.get('quantity')})")
    else:
        print(f"   Ошибка: {response.text}")
    print()
    
    # 4. Добавить нового пользователя
    print("➕ Тест: Добавить нового пользователя")
    new_user = {
        "name": "Тестовый Пользователь",
        "email": "test@example.com"
    }
    response = requests.post(f"{base_url}/users/", json=new_user)
    print(f"   Статус: {response.status_code}")
    if response.status_code == 200:
        print(f"   ✅ Пользователь добавлен: {response.json()}")
    else:
        print(f"   ❌ Ошибка: {response.text}")
    print()
    
    # 5. Распределить призы
    print("🎲 Тест: Распределить призы")
    response = requests.post(f"{base_url}/distribute/")
    print(f"   Статус: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"   ✅ Распределение завершено")
        if "total_users" in result:
            print(f"     Всего пользователей: {result['total_users']}")
            print(f"     Всего призов: {result['total_prizes']}")
    else:
        print(f"   ❌ Ошибка: {response.text}")
    print()
    
    # 6. Получить статистику
    print("📊 Тест: Получить статистику")
    response = requests.get(f"{base_url}/stats/")
    print(f"   Статус: {response.status_code}")
    if response.status_code == 200:
        stats = response.json()
        print(f"   Статистика:")
        print(f"     👥 Всего пользователей: {stats.get('total_users', 0)}")
        print(f"     🎁 С призами: {stats.get('users_with_prizes', 0)}")
        print(f"     😔 Без призов: {stats.get('users_without_prizes', 0)}")
    else:
        print(f"   Ошибка: {response.text}")
    print()
    
    # 7. Проверка здоровья
    print("🏥 Тест: Проверка здоровья API")
    try:
        response = requests.get(f"{base_url}/api/health")
        print(f"   Статус: {response.status_code}")
        if response.status_code == 200:
            health = response.json()
            print(f"   ✅ API здоров: {health}")
    except:
        print(f"   ⚠️  Эндпоинт /api/health недоступен")
    
    print()
    print("=" * 60)
    print("✅ Тестирование завершено!")

def quick_test(base_url):
    """Быстрый тест API"""
    print(f"⚡ Быстрый тест API: {base_url}")
    
    endpoints = [
        ("/", "GET", None),
        ("/users/", "GET", None),
        ("/prizes/", "GET", None),
        ("/stats/", "GET", None),
        ("/api/health", "GET", None),
    ]
    
    for endpoint, method, data in endpoints:
        try:
            if method == "GET":
                response = requests.get(f"{base_url}{endpoint}")
            elif method == "POST":
                response = requests.post(f"{base_url}{endpoint}", json=data)
            
            status = "✅" if 200 <= response.status_code < 300 else "❌"
            print(f"{status} {endpoint}: {response.status_code}")
            
        except Exception as e:
            print(f"❌ {endpoint}: Ошибка - {e}")

def execute_command(base_url, command, **kwargs):
    """Выполнить одну команду"""
    if command == "get-users":
        response = requests.get(f"{base_url}/users/")
        return response.json()
    elif command == "get-prizes":
        response = requests.get(f"{base_url}/prizes/")
        return response.json()
    elif command == "distribute":
        response = requests.post(f"{base_url}/distribute/")
        return response.json()
    elif command == "stats":
        response = requests.get(f"{base_url}/stats/")
        return response.json()
    elif command == "add-user":
        response = requests.post(f"{base_url}/users/", json=kwargs)
        return response.json()
    elif command == "add-prize":
        response = requests.post(f"{base_url}/prizes/", json=kwargs)
        return response.json()
    else:
        return {"error": f"Неизвестная команда: {command}"}

if __name__ == "__main__":
    # Получаем URL из аргументов или используем по умолчанию
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    
    # Если переданы дополнительные аргументы для команд
    if len(sys.argv) > 2:
        command = sys.argv[2]
        
        if command == "quick":
            quick_test(base_url)
        elif command == "full":
            test_api(base_url)
        else:
            # Пытаемся выполнить команду
            kwargs = {}
            for arg in sys.argv[3:]:
                if "=" in arg:
                    key, value = arg.split("=", 1)
                    kwargs[key] = value
            
            result = execute_command(base_url, command, **kwargs)
            print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        # Запускаем полный тест по умолчанию
        test_api(base_url)