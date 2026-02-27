import os
import json
import io
from flask import Flask, render_template, request, send_file, jsonify, session
from database import db, FoodItem, Recipe, RecipeIngredient
from nutrition_calculator import NutritionCalculator, RecipeParser
from recipe_optimizer import RecipeOptimizer
from recipe_suggester import RecipeSuggester   # optional, remove if not needed
import openai
from dotenv import load_dotenv
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

load_dotenv()

# Ensure instance folder exists
basedir = os.path.abspath(os.path.dirname(__file__))
instance_path = os.path.join(basedir, 'instance')
os.makedirs(instance_path, exist_ok=True)

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key-change-this')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(instance_path, 'nutrition.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
openai.api_key = os.getenv('OPENAI_API_KEY')

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate_label():
    try:
        recipe_text = request.form['recipe']
        servings = int(request.form.get('servings', 1))
        
        parser = RecipeParser(openai.api_key)
        ingredients = parser.parse_recipe(recipe_text)
        
        if not ingredients:
            return render_template('index.html', error="No ingredients could be parsed. Please check your recipe format or try a different recipe.")
        
        calculator = NutritionCalculator()
        nutrition_data = calculator.calculate_total(ingredients, servings)
        
        # Save recipe
        recipe = Recipe(
            name=request.form.get('recipe_name', 'My Recipe'),
            servings=servings
        )
        db.session.add(recipe)
        db.session.flush()
        
        for ing in ingredients:
            if ing.get('food_item_id'):
                recipe_ing = RecipeIngredient(
                    recipe_id=recipe.id,
                    food_item_id=ing['food_item_id'],
                    quantity=ing['quantity_g'],
                    unit='g'
                )
                db.session.add(recipe_ing)
        
        db.session.commit()
        
        session['last_nutrition'] = nutrition_data
        session['last_recipe_name'] = recipe.name
        
        return render_template('result.html', 
                             nutrition=nutrition_data,
                             recipe_name=recipe.name,
                             servings=servings)
    
    except Exception as e:
        return render_template('index.html', error=str(e))

@app.route('/download-pdf')
def download_pdf():
    nutrition = session.get('last_nutrition', {})
    recipe_name = session.get('last_recipe_name', 'Nutrition Facts')
    
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    y = height - 50
    p.setFont("Helvetica-Bold", 16)
    p.drawString(50, y, "Nutrition Facts")
    
    y -= 30
    p.setFont("Helvetica", 12)
    p.drawString(50, y, f"Serving Size: {nutrition.get('serving_size', '100g')}")
    
    y -= 30
    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, y, "Amount Per Serving")
    
    y -= 25
    p.setFont("Helvetica", 12)
    p.drawString(50, y, f"Calories: {nutrition.get('energy_kcal', 0)}")
    
    y -= 20
    p.drawString(50, y, f"Total Fat: {nutrition.get('fat_g', 0)}g")
    y -= 20
    p.drawString(70, y, f"Saturated Fat: {nutrition.get('saturated_fat_g', 0)}g")
    y -= 20
    p.drawString(50, y, f"Carbohydrates: {nutrition.get('carbohydrates_g', 0)}g")
    y -= 20
    p.drawString(70, y, f"Sugar: {nutrition.get('sugar_g', 0)}g")
    y -= 20
    p.drawString(50, y, f"Protein: {nutrition.get('protein_g', 0)}g")
    y -= 20
    p.drawString(50, y, f"Sodium: {nutrition.get('sodium_mg', 0)}mg")
    
    p.save()
    buffer.seek(0)
    
    return send_file(buffer, 
                    download_name=f"{recipe_name}_label.pdf",
                    as_attachment=True)

@app.route('/optimizer')
def optimizer_page():
    return render_template('optimizer.html')

@app.route('/optimize', methods=['POST'])
def optimize_recipe():
    try:
        targets = {
            'energy_kcal': float(request.form.get('calories', 0)),
            'protein_g': float(request.form.get('protein', 0)),
            'fat_g': float(request.form.get('fat', 0)),
            'carbohydrates_g': float(request.form.get('carbs', 0)),
            'fiber_g': float(request.form.get('fiber', 0)),
            'sodium_mg': float(request.form.get('sodium', 0))
        }
        targets = {k: v for k, v in targets.items() if v > 0}
        
        ingredients = FoodItem.query.all()
        optimizer = RecipeOptimizer()
        result = optimizer.find_ingredients_for_targets(targets, ingredients)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# Optional: suggest from ingredients (extra feature)
@app.route('/suggest')
def suggest_page():
    return render_template('suggest.html')

@app.route('/suggest-recipes', methods=['POST'])
def suggest_recipes():
    try:
        calorie_target = float(request.form['calorie_target'])
        ingredients_data = request.form.getlist('ingredients[]')
        quantities = request.form.getlist('quantities[]')
        
        available = []
        for i, ing_name in enumerate(ingredients_data):
            if ing_name.strip() and i < len(quantities) and quantities[i].strip():
                food = FoodItem.query.filter(FoodItem.name.ilike(f"%{ing_name.strip()}%")).first()
                if food:
                    available.append({
                        'id': food.id,
                        'name': food.name,
                        'quantity_g': float(quantities[i])
                    })
        
        if not available:
            return jsonify({'error': 'No valid ingredients found.'}), 400
        
        suggester = RecipeSuggester(calorie_target, tolerance=0.15)
        suggestions = suggester.suggest_from_ingredients(available)
        return jsonify(suggestions)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True)