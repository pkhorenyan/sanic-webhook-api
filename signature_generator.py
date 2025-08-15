import hashlib
import json
import uuid

# Конфигурация (та же что в app.py)
WEBHOOK_SECRET_KEY = "gfdmhghif38yrf9ew0jkf32"


def calc_signature(payload: dict) -> str:
    """
    Вычисление подписи для webhook согласно техническому заданию
    """
    # Получаем все ключи кроме signature и сортируем по алфавиту
    keys = sorted([k for k in payload.keys() if k != "signature"])

    # Конкатенируем значения в алфавитном порядке ключей + секретный ключ
    concat_str = "".join(str(payload[k]) for k in keys) + WEBHOOK_SECRET_KEY

    print(f"Строка для хеширования: {concat_str}")

    # Вычисляем SHA256
    signature = hashlib.sha256(concat_str.encode()).hexdigest()
    return signature


def generate_test_transaction():
    """Генерирует тестовую транзакцию с подписью"""
    transaction = {
        "transaction_id": str(uuid.uuid4()),
        "user_id": 2,  # ID тестового пользователя
        "account_id": 1,  # ID счета тестового пользователя
        "amount": 100.50,
    }

    # Добавляем подпись
    transaction["signature"] = calc_signature(transaction)

    return transaction



def interactive_signature_generator():
    """Интерактивный генератор подписей"""
    print("=== Генератор подписей для webhook ===")
    print("Введите данные для транзакции:")

    try:
        transaction_id = input("Transaction ID (или Enter для автогенерации): ").strip()
        if not transaction_id:
            transaction_id = str(uuid.uuid4())

        user_id = int(input("User ID (по умолчанию 2): ") or "2")
        account_id = int(input("Account ID (по умолчанию 1): ") or "1")
        amount = float(input("Amount (по умолчанию 100.50): ") or "100.50")

        payload = {
            "transaction_id": transaction_id,
            "user_id": user_id,
            "account_id": account_id,
            "amount": amount,
        }

        signature = calc_signature(payload)
        payload["signature"] = signature

        print("\n=== Готовый JSON для Postman ===")
        print(json.dumps(payload, indent=2))

        print(f"\n=== Для curl ===")
        print(f"curl -X POST http://localhost:8000/webhook/payment \\")
        print(f"  -H 'Content-Type: application/json' \\")
        print(f"  -d '{json.dumps(payload)}'")

    except KeyboardInterrupt:
        print("\nОтменено пользователем")
    except Exception as e:
        print(f"Ошибка: {e}")


if __name__ == "__main__":
    print("Выберите действие:")
    print("1 - Сгенерировать тестовую транзакцию")
    print("2 - Интерактивный генератор")

    choice = input("Введите номер (1-2): ").strip()

    if choice == "1":
        transaction = generate_test_transaction()
        print("=== Сгенерированная транзакция ===")
        print(json.dumps(transaction, indent=2))
    elif choice == "2":
        interactive_signature_generator()
    else:
        print("Неверный выбор")

    input("\nНажмите Enter для выхода...")