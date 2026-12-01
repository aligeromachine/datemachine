# justfile

# Показать список всех команд
default:
    @just --list

# Синхронизировать зависимости (создать .venv и установить всё)
sync:
    uv sync --all-groups

# Добавить пакет в зависимости (пример: just add requests)
add package:
    uv add {{package}}

# Все рецепты ниже используют --no-sync: окружение обновляется
# только явно, командой `just sync` (без неожиданных обращений к сети).

# Запустить пример использования
run:
    uv run --no-sync main.py

# Проверить код: линтер, форматирование, типы
lint *args:
    uv run --no-sync ruff check {{args}} .
    uv run --no-sync ruff format --check .
    uv run --no-sync ty check

# Отформатировать код и применить автоисправления
fmt:
    uv run --no-sync ruff format .
    uv run --no-sync ruff check --fix .

# Запустить тесты
test *args:
    uv run --no-sync pytest tests/ {{args}} -v

# Запустить тесты с покрытием
test-cov:
    uv run --no-sync pytest tests/ --cov=datetimemachine

# Собрать дистрибутивы (wheel + sdist)
build:
    uv build

# Мягкая очистка: окружение и артефакты, лок-файл и кеш uv сохраняются
clean:
    rm -rf .venv .pytest_cache .ruff_cache dist
    find . -type d -name __pycache__ -prune -exec rm -rf {} +

# Жёсткий сброс: ещё и лок-файл, и глобальный кеш uv
nuke: clean
    rm -f uv.lock
    uv cache clean

# Выложить релиз: тег и push
release *args:
    git tag {{args}}
    git push origin {{args}}
