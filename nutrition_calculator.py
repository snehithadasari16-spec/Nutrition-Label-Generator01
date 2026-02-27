import openai
import json
import re
from database import FoodItem

class RecipeParser:
    def __init__(self, api_key):
        openai.api_key = api_key
    
    def parse_recipe(self, recipe_text):
        try:
            ingredients = self._parse_with_openai(recipe_text)
            if ingredients:
                return ingredients
        except Exception as e:
            print(f"OpenAI parsing failed: {e}")
        return self._simple_parse(recipe_text)
    
    def _parse_with_openai(self, recipe_text):
        prompt = f"""
        Parse this recipe into structured ingredients with quantities and units.
        Convert all quantities to grams where possible.
        Recipe: {recipe_text}
        Return a JSON array of objects with:
        - ingredient_name: standardized name
        - original_quantity: number
        - original_unit: unit
        - quantity_g: estimated grams
        """
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a recipe parser. Output only valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        content = response.choices[0].message.content
        data = json.loads(content)
        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, list):
                    ingredients = value
                    break
            else:
                ingredients = [data] if 'ingredient_name' in data else []
        else:
            ingredients = data
        return self._match_food_items(ingredients)
    
    def _simple_parse(self, recipe_text):
        pattern = r'(\d+\.?\d*)\s*([a-zA-Z]+)\s+([a-zA-Z\s]+)'
        matches = re.findall(pattern, recipe_text)
        ingredients = []
        for quantity, unit, name in matches:
            quantity = float(quantity)
            if unit in ['g', 'gram', 'grams']:
                qty_g = quantity
            elif unit in ['kg', 'kilogram']:
                qty_g = quantity * 1000
            elif unit in ['ml', 'milliliter']:
                qty_g = quantity
            elif unit in ['tbsp', 'tablespoon']:
                qty_g = quantity * 15
            elif unit in ['tsp', 'teaspoon']:
                qty_g = quantity * 5
            elif unit in ['cup', 'cups']:
                qty_g = quantity * 240
            else:
                qty_g = quantity
            ingredients.append({
                'ingredient_name': name.strip(),
                'original_quantity': quantity,
                'original_unit': unit,
                'quantity_g': qty_g
            })
        return self._match_food_items(ingredients)
    
    def _match_food_items(self, ingredients):
        for ing in ingredients:
            name = ing['ingredient_name'].lower()
            food = FoodItem.query.filter(FoodItem.name.ilike(name)).first()
            if not food:
                words = name.split()
                for word in words:
                    if len(word) > 3:
                        food = FoodItem.query.filter(FoodItem.name.ilike(f'%{word}%')).first()
                        if food:
                            break
            if food:
                ing['food_item_id'] = food.id
                ing['nutrition_per_100g'] = {
                    'energy_kcal': food.energy_kcal,
                    'protein_g': food.protein_g,
                    'fat_g': food.fat_g,
                    'saturated_fat_g': food.saturated_fat_g,
                    'carbohydrates_g': food.carbohydrates_g,
                    'sugar_g': food.sugar_g,
                    'fiber_g': food.fiber_g,
                    'sodium_mg': food.sodium_mg,
                    'cholesterol_mg': food.cholesterol_mg
                }
            else:
                ing['food_item_id'] = None
                ing['nutrition_per_100g'] = {k:0 for k in ['energy_kcal','protein_g','fat_g','saturated_fat_g','carbohydrates_g','sugar_g','fiber_g','sodium_mg','cholesterol_mg']}
        return ingredients

class NutritionCalculator:
    def __init__(self):
        self.nutrients = ['energy_kcal','protein_g','fat_g','saturated_fat_g','carbohydrates_g','sugar_g','fiber_g','sodium_mg','cholesterol_mg']
    
    def calculate_total(self, ingredients, servings=1):
        totals = {n:0 for n in self.nutrients}
        total_weight = 0
        for ing in ingredients:
            if 'nutrition_per_100g' in ing:
                factor = ing['quantity_g'] / 100
                total_weight += ing['quantity_g']
                for n in self.nutrients:
                    if ing['nutrition_per_100g'].get(n):
                        totals[n] += ing['nutrition_per_100g'][n] * factor
        totals = self._apply_fssai_rounding(totals)
        if servings > 1:
            per_serving = {}
            for k,v in totals.items():
                per_serving[k] = round(v / servings,1)
            totals['per_serving'] = per_serving
        totals['serving_size'] = f"{total_weight}g" if total_weight>0 else "100g"
        return totals
    
    def _apply_fssai_rounding(self, values):
        rounded = {}
        for k,v in values.items():
            if v < 0.5:
                rounded[k] = 0
            elif v < 1:
                rounded[k] = round(v,1)
            else:
                rounded[k] = round(v)
        return rounded