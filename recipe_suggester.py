import itertools
from database import FoodItem
import numpy as np

class RecipeSuggester:
    def __init__(self, calorie_target, tolerance=0.1):
        self.calorie_target = calorie_target
        self.tolerance = tolerance
        self.min_cal = calorie_target * (1 - tolerance)
        self.max_cal = calorie_target * (1 + tolerance)
    
    def suggest_from_ingredients(self, available_items, max_ingredients=4):
        item_ids = [item['id'] for item in available_items]
        food_items = FoodItem.query.filter(FoodItem.id.in_(item_ids)).all()
        food_map = {f.id: f for f in food_items}
        
        ingredients = []
        for av in available_items:
            f = food_map.get(av['id'])
            if f:
                ingredients.append({
                    'id': av['id'],
                    'name': f.name,
                    'brand': f.brand,
                    'category': f.category,
                    'energy_per_100g': f.energy_kcal or 0,
                    'protein_per_100g': f.protein_g or 0,
                    'fat_per_100g': f.fat_g or 0,
                    'carbs_per_100g': f.carbohydrates_g or 0,
                    'fiber_per_100g': f.fiber_g or 0,
                    'sodium_per_100g': f.sodium_mg or 0,
                    'max_qty': av['quantity_g']
                })
        
        results = []
        for n in range(1, min(max_ingredients, len(ingredients)) + 1):
            for combo in itertools.combinations(ingredients, n):
                multipliers = [1.0, 0.75, 0.5, 0.25]
                for mults in itertools.product(multipliers, repeat=n):
                    quantities = [combo[i]['max_qty'] * mults[i] for i in range(n)]
                    totals = self._calculate_totals(combo, quantities)
                    if self.min_cal <= totals['energy_kcal'] <= self.max_cal:
                        results.append({
                            'ingredients': [
                                {
                                    'name': combo[i]['name'],
                                    'brand': combo[i]['brand'],
                                    'quantity_g': round(quantities[i], 1),
                                    'max_available': combo[i]['max_qty']
                                } for i in range(n)
                            ],
                            'nutrition': totals,
                            'calorie_match': round(totals['energy_kcal'], 1)
                        })
        
        unique = []
        seen = set()
        for r in results:
            key = tuple(sorted((ing['name'], ing['quantity_g']) for ing in r['ingredients']))
            if key not in seen:
                seen.add(key)
                unique.append(r)
        unique.sort(key=lambda x: abs(x['calorie_match'] - self.calorie_target))
        return unique[:20]
    
    def _calculate_totals(self, ingredients, quantities):
        totals = {'energy_kcal':0, 'protein_g':0, 'fat_g':0, 'carbohydrates_g':0, 'fiber_g':0, 'sodium_mg':0}
        for ing, qty in zip(ingredients, quantities):
            factor = qty / 100
            totals['energy_kcal'] += ing['energy_per_100g'] * factor
            totals['protein_g'] += ing['protein_per_100g'] * factor
            totals['fat_g'] += ing['fat_per_100g'] * factor
            totals['carbohydrates_g'] += ing['carbs_per_100g'] * factor
            totals['fiber_g'] += ing['fiber_per_100g'] * factor
            totals['sodium_mg'] += ing['sodium_per_100g'] * factor
        for k in totals:
            totals[k] = round(totals[k], 1)
        return totals