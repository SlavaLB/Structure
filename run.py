import os
import time

os.system("docker compose up --build -d")
time.sleep(5)
os.system("python populate_db.py")
print("Готово!")
print("Создан Суперпользователь")
print("Логин admin")
print("Пароль admin")
print("Главная страница - http://localhost:8000/")
print("Админ зона - http://localhost:8000/admin")
