import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app
from database import db, FoodItem

food_data = [
    # Oils
    {'name': 'Olive Oil', 'brand': 'Generic', 'category': 'oil', 'energy_kcal': 884, 'fat_g': 100, 'saturated_fat_g': 14, 'carbohydrates_g': 0, 'protein_g': 0, 'sodium_mg': 2, 'is_liquid': True, 'density_g_per_ml': 0.92},
    {'name': 'Freedom Oil', 'brand': 'Freedom', 'category': 'oil', 'energy_kcal': 884, 'fat_g': 100, 'saturated_fat_g': 12, 'carbohydrates_g': 0, 'protein_g': 0, 'sodium_mg': 0, 'is_liquid': True, 'density_g_per_ml': 0.92},
    {'name': 'Coconut Oil', 'brand': 'Generic', 'category': 'oil', 'energy_kcal': 862, 'fat_g': 100, 'saturated_fat_g': 87, 'carbohydrates_g': 0, 'protein_g': 0, 'sodium_mg': 0, 'is_liquid': True, 'density_g_per_ml': 0.92},
    {'name': 'Sunflower Oil', 'brand': 'Generic', 'category': 'oil', 'energy_kcal': 884, 'fat_g': 100, 'saturated_fat_g': 11, 'carbohydrates_g': 0, 'protein_g': 0, 'sodium_mg': 0, 'is_liquid': True, 'density_g_per_ml': 0.92},
    {'name': 'Mustard Oil', 'brand': 'Generic', 'category': 'oil', 'energy_kcal': 884, 'fat_g': 100, 'saturated_fat_g': 12, 'carbohydrates_g': 0, 'protein_g': 0, 'sodium_mg': 0, 'is_liquid': True, 'density_g_per_ml': 0.92},
    
    # Grains & Flours
    {'name': 'Basmati Rice', 'brand': 'Generic', 'category': 'grain', 'energy_kcal': 360, 'carbohydrates_g': 79, 'protein_g': 6.5, 'fat_g': 0.8, 'fiber_g': 1.4, 'sodium_mg': 1},
    {'name': 'Brown Rice', 'brand': 'Generic', 'category': 'grain', 'energy_kcal': 362, 'carbohydrates_g': 76, 'protein_g': 7.5, 'fat_g': 2.7, 'fiber_g': 3.4, 'sodium_mg': 5},
    {'name': 'Whole Wheat Flour', 'brand': 'Generic', 'category': 'grain', 'energy_kcal': 340, 'carbohydrates_g': 72, 'protein_g': 13, 'fat_g': 2.5, 'fiber_g': 12, 'sodium_mg': 2},
    {'name': 'White Flour (Maida)', 'brand': 'Generic', 'category': 'grain', 'energy_kcal': 364, 'carbohydrates_g': 76, 'protein_g': 10, 'fat_g': 1, 'fiber_g': 2.7, 'sodium_mg': 2},
    {'name': 'Oats', 'brand': 'Generic', 'category': 'grain', 'energy_kcal': 389, 'carbohydrates_g': 66, 'protein_g': 16.9, 'fat_g': 6.9, 'fiber_g': 10.6, 'sodium_mg': 2},
    {'name': 'Quinoa', 'brand': 'Generic', 'category': 'grain', 'energy_kcal': 368, 'carbohydrates_g': 64, 'protein_g': 14, 'fat_g': 6, 'fiber_g': 7, 'sodium_mg': 5},
    
    # Dairy
    {'name': 'Milk', 'brand': 'Generic', 'category': 'dairy', 'energy_kcal': 42, 'protein_g': 3.4, 'fat_g': 1, 'carbohydrates_g': 5, 'sugar_g': 5, 'calcium_mg': 125, 'is_liquid': True, 'density_g_per_ml': 1.03},
    {'name': 'Tonned Milk', 'brand': 'Amul', 'category': 'dairy', 'energy_kcal': 58, 'protein_g': 3.1, 'fat_g': 3.5, 'carbohydrates_g': 4.8, 'sugar_g': 4.8, 'calcium_mg': 120},
    {'name': 'Curd', 'brand': 'Generic', 'category': 'dairy', 'energy_kcal': 61, 'protein_g': 3.1, 'fat_g': 4, 'carbohydrates_g': 4.7, 'sugar_g': 4.7, 'calcium_mg': 120},
    {'name': 'Paneer', 'brand': 'Generic', 'category': 'dairy', 'energy_kcal': 321, 'protein_g': 25, 'fat_g': 25, 'carbohydrates_g': 3.6, 'saturated_fat_g': 16, 'calcium_mg': 500},
    {'name': 'Cheddar Cheese', 'brand': 'Generic', 'category': 'dairy', 'energy_kcal': 404, 'protein_g': 23, 'fat_g': 33, 'saturated_fat_g': 19, 'carbohydrates_g': 1.3, 'sodium_mg': 621, 'calcium_mg': 720},
    {'name': 'Butter', 'brand': 'Generic', 'category': 'dairy', 'energy_kcal': 717, 'fat_g': 81, 'saturated_fat_g': 51, 'protein_g': 0.9, 'carbohydrates_g': 0.1, 'sodium_mg': 11},
    
    # Proteins
    {'name': 'Chicken Breast', 'brand': 'Generic', 'category': 'meat', 'energy_kcal': 165, 'protein_g': 31, 'fat_g': 3.6, 'saturated_fat_g': 1.0, 'sodium_mg': 74, 'cholesterol_mg': 85},
    {'name': 'Eggs', 'brand': 'Generic', 'category': 'protein', 'energy_kcal': 155, 'protein_g': 13, 'fat_g': 11, 'saturated_fat_g': 3.3, 'carbohydrates_g': 1.1, 'sodium_mg': 124, 'cholesterol_mg': 373},
    {'name': 'Egg White', 'brand': 'Generic', 'category': 'protein', 'energy_kcal': 52, 'protein_g': 11, 'fat_g': 0.2, 'sodium_mg': 166},
    {'name': 'Salmon', 'brand': 'Generic', 'category': 'fish', 'energy_kcal': 208, 'protein_g': 20, 'fat_g': 13},
    {'name': 'Chickpeas', 'brand': 'Generic', 'category': 'legume', 'energy_kcal': 139, 'protein_g': 7.6, 'fat_g': 2.3, 'carbohydrates_g': 22.5, 'fiber_g': 7.6, 'sodium_mg': 7},
    {'name': 'Lentils (Masoor)', 'brand': 'Generic', 'category': 'legume', 'energy_kcal': 116, 'protein_g': 9, 'fat_g': 0.4, 'carbohydrates_g': 20, 'fiber_g': 8, 'sodium_mg': 2},
    {'name': 'Tofu', 'brand': 'Generic', 'category': 'protein', 'energy_kcal': 76, 'protein_g': 8, 'fat_g': 4.8, 'carbohydrates_g': 1.9, 'fiber_g': 0.3, 'calcium_mg': 350},
    
    # Vegetables
    {'name': 'Potato', 'brand': 'Generic', 'category': 'vegetable', 'energy_kcal': 77, 'carbohydrates_g': 17, 'protein_g': 2, 'fiber_g': 2.2, 'vitamin_c_mg': 19.7, 'potassium_mg': 425},
    {'name': 'Sweet Potato', 'brand': 'Generic', 'category': 'vegetable', 'energy_kcal': 86, 'carbohydrates_g': 20, 'protein_g': 1.6, 'fiber_g': 3, 'vitamin_a_mcg': 709},
    {'name': 'Spinach', 'brand': 'Generic', 'category': 'vegetable', 'energy_kcal': 23, 'protein_g': 2.9, 'fat_g': 0.4, 'carbohydrates_g': 3.6, 'fiber_g': 2.2, 'iron_mg': 2.7, 'calcium_mg': 99},
    {'name': 'Onion', 'brand': 'Generic', 'category': 'vegetable', 'energy_kcal': 40, 'carbohydrates_g': 9.3, 'protein_g': 1.1, 'fiber_g': 1.7, 'vitamin_c_mg': 7.4},
    {'name': 'Tomato', 'brand': 'Generic', 'category': 'vegetable', 'energy_kcal': 18, 'carbohydrates_g': 3.9, 'protein_g': 0.9, 'fiber_g': 1.2, 'vitamin_c_mg': 14},
    {'name': 'Carrot', 'brand': 'Generic', 'category': 'vegetable', 'energy_kcal': 41, 'carbohydrates_g': 10, 'protein_g': 0.9, 'fiber_g': 2.8, 'vitamin_a_mcg': 835},
    {'name': 'Broccoli', 'brand': 'Generic', 'category': 'vegetable', 'energy_kcal': 34, 'carbohydrates_g': 7, 'protein_g': 2.8, 'fiber_g': 2.6, 'vitamin_c_mg': 89},
    
    # Fruits
    {'name': 'Apple', 'brand': 'Generic', 'category': 'fruit', 'energy_kcal': 52, 'carbohydrates_g': 14, 'sugar_g': 10, 'fiber_g': 2.4, 'vitamin_c_mg': 4.6},
    {'name': 'Banana', 'brand': 'Generic', 'category': 'fruit', 'energy_kcal': 89, 'carbohydrates_g': 23, 'sugar_g': 12, 'fiber_g': 2.6, 'potassium_mg': 358},
    {'name': 'Orange', 'brand': 'Generic', 'category': 'fruit', 'energy_kcal': 47, 'carbohydrates_g': 12, 'sugar_g': 9, 'fiber_g': 2.4, 'vitamin_c_mg': 53},
    {'name': 'Avocado', 'brand': 'Generic', 'category': 'fruit', 'energy_kcal': 160, 'fat_g': 15, 'carbohydrates_g': 9, 'fiber_g': 7, 'protein_g': 2, 'potassium_mg': 485},
    
    # Nuts & Seeds
    {'name': 'Almonds', 'brand': 'Generic', 'category': 'nut', 'energy_kcal': 579, 'fat_g': 50, 'protein_g': 21, 'carbohydrates_g': 22, 'fiber_g': 12.5, 'calcium_mg': 269},
    {'name': 'Peanuts', 'brand': 'Generic', 'category': 'nut', 'energy_kcal': 567, 'fat_g': 49, 'protein_g': 26, 'carbohydrates_g': 16, 'fiber_g': 8.5},
    {'name': 'Walnuts', 'brand': 'Generic', 'category': 'nut', 'energy_kcal': 654, 'fat_g': 65, 'protein_g': 15, 'carbohydrates_g': 14, 'fiber_g': 6.7},
    {'name': 'Chia Seeds', 'brand': 'Generic', 'category': 'seed', 'energy_kcal': 486, 'fat_g': 31, 'protein_g': 17, 'carbohydrates_g': 42, 'fiber_g': 34, 'calcium_mg': 631},
    
    # Sweeteners
    {'name': 'Sugar', 'brand': 'Generic', 'category': 'sweetener', 'energy_kcal': 387, 'carbohydrates_g': 100, 'sugar_g': 100},
    {'name': 'Honey', 'brand': 'Generic', 'category': 'sweetener', 'energy_kcal': 304, 'carbohydrates_g': 82, 'sugar_g': 82, 'is_liquid': True, 'density_g_per_ml': 1.42},
    {'name': 'Jaggery', 'brand': 'Generic', 'category': 'sweetener', 'energy_kcal': 383, 'carbohydrates_g': 95, 'sugar_g': 80, 'iron_mg': 11},
    
    # Beverages
    {'name': 'Milk', 'brand': 'Generic', 'category': 'beverage', 'energy_kcal': 42, 'protein_g': 3.4, 'fat_g': 1, 'carbohydrates_g': 5, 'calcium_mg': 125, 'is_liquid': True},
    {'name': 'Soy Milk', 'brand': 'Generic', 'category': 'beverage', 'energy_kcal': 54, 'protein_g': 3.3, 'fat_g': 1.8, 'carbohydrates_g': 6, 'calcium_mg': 120, 'is_liquid': True},
    {'name': 'Orange Juice', 'brand': 'Generic', 'category': 'beverage', 'energy_kcal': 45, 'carbohydrates_g': 10, 'sugar_g': 8, 'vitamin_c_mg': 50, 'is_liquid': True},
]

def seed_database():
    with app.app_context():
        FoodItem.query.delete()
        for item_data in food_data:
            item = FoodItem(**item_data)
            db.session.add(item)
        db.session.commit()
        print(f"Added {len(food_data)} food items to database.")

if __name__ == '__main__':
    seed_database()