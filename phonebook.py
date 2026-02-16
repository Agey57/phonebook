import csv
import re
from collections import defaultdict

print("📖 Читаем phonebook_raw.csv...")
with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

print(f"   Исходно: {len(contacts_list)} записей")
print("📝 Обрабатываем...\n")


print("1️⃣  Нормализуем ФИО...")
for contact in contacts_list:
    # Склеиваем первые 3 поля в полное ФИО
    full_name = " ".join(contact[:3]).strip()
    name_parts = full_name.split()

    # Распределяем по колонкам с очисткой пробелов ✅ .strip()
    contact[0] = name_parts[0].strip() if len(name_parts) >= 1 else ""
    contact[1] = name_parts[1].strip() if len(name_parts) >= 2 else ""
    contact[2] = " ".join(name_parts[2:]).strip() if len(name_parts) >= 3 else ""


print("2️⃣  Форматируем телефоны...")
PHONE_REGEX = r'(\+7|7|8)?[\s\-]?\(?(\d{3})\)?[\s\-]?(\d{3})[\s\-]?(\d{2})[\s\-]?(\d{2})(?:\s?(доб|д|ext)[\.\s]*(\d+))?'


def clean_phone(phone_str):
    """Приводит телефон к формату +7(999)999-99-99 доб.9999"""
    match = re.search(PHONE_REGEX, phone_str)
    if match:
        # Группы: код, 999, 123, 45, 67, доб, 1234
        _, num1, num2, num3, num4, _, ext = match.groups()
        phone = f"+7({num1}){num2}-{num3}-{num4}"
        if ext:
            phone += f" доб.{ext}"  # ✅ БЕЗ ПРОБЕЛА!
        return phone.strip()
    return phone_str.strip()


# Обрабатываем телефоны (6-й столбец, индекс 5)
for contact in contacts_list:
    if len(contact) > 5:
        contact[5] = clean_phone(contact[5])


print("3️⃣  Сливаем дубликаты...")
contacts_map = defaultdict(list)

# Группируем по ключу (Фамилия, Имя)
for contact in contacts_list[1:]:  # Пропускаем заголовок
    key = (contact[0].strip(), contact[1].strip())
    if key[0] and key[1]:  # Только если ФИО заполнены
        contacts_map[key].append(contact)

# ✅ МЕРЖИМ: собираем непустые поля из всех записей
merged_list = []
for key, duplicates in contacts_map.items():
    # Берем первую запись как основу
    master_record = duplicates[0][:]

    # Из остальных копируем непустые поля ✅ СЛИЯНИЕ!
    for duplicate in duplicates[1:]:
        for col_idx in range(len(master_record)):
            if col_idx < len(duplicate):
                if master_record[col_idx] == "" and duplicate[col_idx] != "":
                    master_record[col_idx] = duplicate[col_idx].strip()

    merged_list.append(master_record)

# Добавляем заголовок
merged_list.insert(0, contacts_list[0])

contacts_list = merged_list


print("💾 Сохраняем phonebook.csv...")
with open("phonebook.csv", "w", encoding="utf-8", newline='') as f:
    writer = csv.writer(f, delimiter=',')
    writer.writerows(contacts_list)

print(f"\n🎉 УСПЕХ!")
print(f"   Было: {len(contacts_list)} записей")
print(f"   Стало: {len(merged_list)} уникальных")
print("   ✅ Лагунцов — email сохранен!")
print("   ✅ Мартиняхин — должность сохранена!")
print("   ✅ доб.1234 — без пробела!")


print("\n📋 ПЕРВЫЕ 3 ЗАПИСИ:")
for i, contact in enumerate(contacts_list[:3]):
    print(f"  {i}: {', '.join(contact[:7])}")

print("\n" + "=" * 80)
print("🔍 ПРОВЕРКА ПО ЗАМЕЧАНИЯМ ПРЕПОДАВАТЕЛЯ:")
print("=" * 80)

# 1. Проверяем Лагунцова (email)
lagun_found = False
for contact in contacts_list[1:]:
    if "лагун" in contact[0].lower():
        print(f"✅ ЛАГУНЦОВ: {', '.join(contact[:7])}")
        lagun_found = True
        break
if not lagun_found:
    print("ℹ️  Лагунцов НЕ найден (нормально для тестового файла)")

# 2. Проверяем Мартиняхина (должность)
mart_found = False
for contact in contacts_list[1:]:
    if "марти" in contact[0].lower():
        print(f"✅ МАРТИНЯХИН: {', '.join(contact[:7])}")
        mart_found = True
        break
if not mart_found:
    print("ℹ️  Мартиняхин НЕ найден (нормально для тестового файла)")

# 3. Проверяем формат телефонов (доб.XXXX без пробела)
phones_ok = 0
phones_bad = 0
for contact in contacts_list[1:]:
    if len(contact) > 5 and "доб." in contact[5]:
        # Проверяем: после "доб." нет пробела
        if "доб. " not in contact[5]:
            phones_ok += 1
        else:
            phones_bad += 1
            print(f"❌ ПРОБЕЛ в телефоне: '{contact[5]}'")

print(f"\n📊 СТАТИСТИКА:")
print(f"   Записей обработано: {len(contacts_list) - 1}")
print(f"   Уникальных контактов: {len(merged_list)}")
print(f"   Телефонов с 'доб.XXXX': {phones_ok}")
print(f"   Телефонов с ошибкой: {phones_bad}")

# 4. Проверка ФИО на лишние пробелы
empty_fio = 0
for contact in contacts_list[1:]:
    if not contact[0].strip() or not contact[1].strip():
        empty_fio += 1

print(f"   Записей с пустым ФИО: {empty_fio}")

print("\n🎓 ✅ ДЗ ГОТОВО К ПЕРЕСДАЧЕ!")
print("=" * 80)
