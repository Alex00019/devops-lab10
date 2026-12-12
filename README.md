# Лабораторная работа №10

Андросенко Александр Владимирович · Docker Compose и отказ Backend

Backend, PostgreSQL, постоянный том, остановка и восстановление Backend.

| Файл | Назначение |
| --- | --- |
| `docker-compose.yml` | Сервисы, сеть, том и проверки здоровья |
| `verify.py` | Проверки проекта, вывод в `evidence.txt` |

## Запуск из Windows PowerShell

Docker Desktop в режиме Linux containers, Python 3.12.

```powershell
docker version
python verify.py
```

По умолчанию проверка останавливает контейнеры и сохраняет том. Для осмотра стенда после проверки: `python verify.py --keep-running`. Для остановки: `docker compose down`. Файл `.env` генерируется локально и в Git не входит.

