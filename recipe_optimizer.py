import itertools
from database import FoodItem
import numpy as np

class RecipeOptimizer:
    def __init__(self):
        self.max_ingredients = 5
    
    def find_ingredients_for_targets(self, targets, available_ingredients, max_combinations=50):
        results = []
        for num_ing in range(1, min(4, len(available_ingredients))):
            combinations = itertools.combinations(available_ingredients, num_ing)
            for combo in combinations:
                for quantities in self._generate_quantities(num_ing, [50, 100, 200]):
                    totals = self._calculate_combo_totals(combo, quantities)
                    score = self._calculate_target_match(totals, targets)
                    if score > 0.7:
                        results.append({
                            'ingredients': [
                                {'name': ing.name, 'quantity_g': q}
                                for ing, q in zip(combo, quantities)
                            ],
                            'nutrition': totals,
                            'match_score': round(score * 100, 1),
                            'missing_nutrients': self._get_missing(targets, totals)
                        })
        results.sort(key=lambda x: x['match_score'], reverse=True)
        return results[:max_combinations]
    
    def _generate_quantities(self, num_ing, possible_quantities):
        return itertools.product(possible_quantities, repeat=num_ing)
    
    def _calculate_combo_totals(self, ingredients, quantities):
        totals = {'energy_kcal':0, 'protein_g':0, 'fat_g':0, 'carbohydrates_g':0, 'fiber_g':0, 'sodium_mg':0}
        for ing, q in zip(ingredients, quantities):
            factor = q / 100
            totals['energy_kcal'] += (ing.energy_kcal or 0) * factor
            totals['protein_g'] += (ing.protein_g or 0) * factor
            totals['fat_g'] += (ing.fat_g or 0) * factor
            totals['carbohydrates_g'] += (ing.carbohydrates_g or 0) * factor
            totals['fiber_g'] += (ing.fiber_g or 0) * factor
            totals['sodium_mg'] += (ing.sodium_mg or 0) * factor
        for k in totals:
            totals[k] = round(totals[k], 1)
        return totals
    
    def _calculate_target_match(self, totals, targets):
        if not targets:
            return 0
        scores = []
        for nutrient, target in targets.items():
            if nutrient in totals and target > 0:
                actual = totals[nutrient]
                if actual >= target * 0.8 and actual <= target * 1.2:
                    score = 1.0
                else:
                    ratio = actual / target
                    if ratio < 0.8:
                        score = ratio / 0.8
                    else:
                        score = 1.2 / ratio
                scores.append(min(score, 1.0))
        return np.mean(scores) if scores else 0
    
    def _get_missing(self, targets, totals):
        missing = []
        for nutrient, target in targets.items():
            if nutrient in totals:
                actual = totals[nutrient]
                if actual < target * 0.8:
                    missing.append({
                        'nutrient': nutrient,
                        'target': target,
                        'actual': actual,
                        'deficit': round(target - actual, 1)
                    })
        return missing