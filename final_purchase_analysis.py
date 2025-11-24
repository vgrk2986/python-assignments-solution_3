
# final_purchase_analysis.py
# Анализ покупок и визитов пользователей
# Задания 1 и 2

import json
import csv
from google.colab import files

def clean_field(field):
    """Очищает поле от кавычек и лишних пробелов"""
    if field:
        cleaned = field.strip().strip('"').strip("'").strip()
        return cleaned
    return field

def create_purchases_dict(uploaded_file):
    """
    Задание 1: Создает словарь покупок из purchase_log.txt
    
    Returns:
        dict: Словарь вида {'user_id': 'category'}
    """
    purchases = {}
    
    content = list(uploaded_file.values())[0].decode('utf-8')
    lines = content.strip().split('
')
    
    for line in lines:
        if not line.strip():
            continue
            
        # Обработка JSON формата
        if line.strip().startswith('{'):
            try:
                data = json.loads(line.strip())
                user_id = clean_field(data.get('user_id'))
                category = clean_field(data.get('category'))
                
                if user_id and category:
                    purchases[user_id] = category
            except json.JSONDecodeError:
                continue
        # Обработка CSV формата
        else:
            parts = line.split(',')
            if len(parts) >= 2 and 'user_id' not in line.lower():
                user_id = clean_field(parts[0])
                category = clean_field(parts[1])
                if user_id and category:
                    purchases[user_id] = category
    
    return purchases

def create_funnel_csv(purchases_dict, uploaded_visit_file):
    """
    Задание 2: Создает funnel.csv с визитами, где были покупки
    
    Returns:
        tuple: (funnel_data, processed_count)
    """
    visit_content = list(uploaded_visit_file.values())[0].decode('utf-8')
    funnel_data = [['user_id', 'source', 'category']]
    processed_count = 0
    
    lines = visit_content.strip().split('
')
    
    for i, line in enumerate(lines):
        if not line.strip():
            continue
            
        user_id = None
        source = None
        
        # Обработка JSON формата
        if line.strip().startswith('{'):
            try:
                data = json.loads(line.strip())
                user_id = clean_field(data.get('user_id'))
                source = clean_field(data.get('source'))
            except json.JSONDecodeError:
                continue
        
        # Обработка CSV формата
        if user_id is None:
            parts = line.split(',')
            if len(parts) >= 2:
                # Пропускаем заголовок
                if i == 0 and ('user_id' in line.lower() or 'user' in line.lower()):
                    continue
                user_id = clean_field(parts[0])
                source = clean_field(parts[1]) if len(parts) > 1 else 'unknown'
        
        # Проверяем совпадение с покупками
        if user_id and user_id in purchases_dict:
            category = purchases_dict[user_id]
            funnel_data.append([user_id, source, category])
            processed_count += 1
    
    return funnel_data, processed_count

def save_files(funnel_data, purchases, processed_count):
    """Сохраняет итоговые файлы с правильной кодировкой"""
    
    # Сохраняем funnel.csv с UTF-8 BOM для Excel
    with open('funnel.csv', 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(funnel_data)
    
    # Создаем и сохраняем отчет
    report_content = f"""ОТЧЕТ ПО ВЫПОЛНЕНИЮ
==================
Задание 1: Создан словарь покупок - {len(purchases)} записей
Задание 2: Создан funnel.csv - {processed_count} записей

Топ категорий покупок:"""
    
    # Статистика по категориям
    category_count = {}
    for category in purchases.values():
        category_count[category] = category_count.get(category, 0) + 1
    
    sorted_categories = sorted(category_count.items(), key=lambda x: x[1], reverse=True)
    for category, count in sorted_categories[:5]:
        report_content += f"
- {category}: {count}"
    
    # Сохраняем отчет с UTF-8 BOM
    bom = b'ï»¿'
    with open('execution_report.txt', 'wb') as f:
        f.write(bom)
        f.write(report_content.encode('utf-8'))

def main():
    """Основная функция выполнения заданий"""
    print("=== АНАЛИЗ ПОКУПОК И ВИЗИТОВ ПОЛЬЗОВАТЕЛЕЙ ===
")
    
    # Задание 1: Создание словаря покупок
    print("🎯 ЗАДАНИЕ 1: Создание словаря покупок")
    print("Загрузите файл purchase_log.txt:")
    uploaded_purchase = files.upload()
    
    if not uploaded_purchase:
        print("❌ Файл purchase_log.txt не загружен!")
        return
    
    purchases = create_purchases_dict(uploaded_purchase)
    print(f"✓ Создан словарь покупок с {len(purchases)} записями")
    
    # Показываем примеры записей
    print("Примеры записей:")
    for i, (user_id, category) in enumerate(list(purchases.items())[:2]):
        print(f"  {user_id} '{category}'")
    
    # Задание 2: Создание funnel.csv
    print("
🎯 ЗАДАНИЕ 2: Создание funnel.csv")
    print("Загрузите файл visit_log.csv:")
    uploaded_visit = files.upload()
    
    if not uploaded_visit:
        print("❌ Файл visit_log.csv не загружен!")
        return
    
    funnel_data, processed_count = create_funnel_csv(purchases, uploaded_visit)
    
    if processed_count > 0:
        # Сохраняем файлы
        save_files(funnel_data, purchases, processed_count)
        
        # Показываем результаты
        print(f"
📊 РЕЗУЛЬТАТЫ:")
        print(f"- Записей в funnel.csv: {processed_count}")
        print("- Первые 5 записей:")
        for i in range(1, min(6, len(funnel_data))):
            print(f"  {funnel_data[i][0]}, {funnel_data[i][1]}, {funnel_data[i][2]}")
        
        # Скачиваем файлы
        print("
⬇️  Скачивание файлов...")
        files.download('funnel.csv')
        files.download('execution_report.txt')
        
        print("✅ ВЫПОЛНЕНИЕ ЗАВЕРШЕНО!")
        print("📁 Файлы funnel.csv и execution_report.txt скачаны")
        
    else:
        print("❌ Не найдено совпадающих записей между файлами")

# Точка входа
if __name__ == "__main__":
    main()
