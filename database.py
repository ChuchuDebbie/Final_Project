'''Database operations for the weekly meal planner,
saves and retrieves weekly groceries, preferences, meal plan, and ratings with SQlite.
'''
import json
import sqlite3
from datetime import datetime

DB_FILE = 'weekly_meal_planner.db'

def init_db():
    '''initialize the database and create tables if they don't exist'''
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Create weeks table: one row for each week's menu
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS weeks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            preferences TEXT
        )
    ''')
    
    # Create groceries table: one row for each item in the grocery list
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS groceries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            week_id INTEGER NOT NULL REFERENCES weeks(id),
            item TEXT NOT NULL
        )
    ''')
    
    # Create recipes table:one row for each dish
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS recipes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            week_id INTEGER NOT NULL REFERENCES weeks(id),
            day TEXT,
            meal TEXT,
            dish TEXT NOT NULL,
            data TEXT NOT NULL,
            rating INTEGER  
        )
    ''')
    #rating is optional, user can rate the dish after trying it.
    # rating scale: 1-5, 1=dislike, 5=love it.
    
    conn.commit()
    conn.close()
    
def week_info(groceries, preferences,menu):
    '''save the groceries, preferences, and menu for a week into the database'''
        
    now=datetime.now().strftime('%Y-%m-%d %H:%M')
        
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
        
        
    # save the current week;the preferences dic stored in JSON text
    sql='INSERT INTO weeks(created_at, preferences) VALUES(?,?)'
    values=(now,json.dumps(preferences))
    cursor.execute(sql,values)
    week_id=cursor.lastrowid # the id is the one which just created by the database
    
       
    # Insert groceries
    for item in groceries:
        sql='INSERT INTO groceries(week_id,item) VALUES(?,?)'
        values=(week_id,item)
        cursor.execute(sql,values)
        
        
    #save each recipe, saved in the Json text format
    for recipe in menu: 
        sql='INSERT INTO recipes(week_id, day, meal, dish, data) VALUES(?,?,?,?,?)'
        values=(week_id,recipe['day'],recipe['meal'],recipe['dish'],json.dumps(recipe))
        cursor.execute(sql,values)
            
        
    conn.commit()
    conn.close()
    return week_id



def get_all_weeks():
    '''
    Get a short summary of every saved week, newest first. It returns a list of dictionary: each dict has 'id' and 'created_at'

    '''
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT id, created_at FROM weeks ORDER BY id DESC")
    rows = cursor.fetchall() # examples: rows = [(2, "2026-12-12 18:10"), (1, "2026-12-12 18:07")]

    conn.close()

    weeks = []
    for row in rows:
        weeks.append({"id": row[0], "created_at": row[1]})
    return weeks


def get_week_details(week_id):
    ''' Get everything saved for one week.

    Args:
        week_id (int): The id of the week.

    Returns:
        dict: Keys "preferences" (dict), "groceries" (list[str]) and
            "menu" (list[dict]). Each recipe also gets "recipe_id" and "rating".
    '''
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # 1. Preferences: JSON text -> dict
    cursor.execute("SELECT preferences FROM weeks WHERE id = ?", (week_id,))
    row = cursor.fetchone()    # one tuple, e.g. ('{"people": 3}',)
    preferences = json.loads(row[0])

    # 2. Groceries: one row per item
    cursor.execute("SELECT item FROM groceries WHERE week_id = ? ORDER BY id", (week_id,))
    groceries = []
    for row in cursor.fetchall():
        groceries.append(row[0])

    # 3. Recipes: JSON text -> dict, plus the recipe id and rating
    cursor.execute("SELECT id, data, rating FROM recipes WHERE week_id = ? ORDER BY id", (week_id,))
    menu = []
    for row in cursor.fetchall():
        recipe = json.loads(row[1])
        recipe["recipe_id"] = row[0]   # needed later to save a rating
        recipe["rating"] = row[2]      # None if not rated yet
        menu.append(recipe)

    conn.close()
    return {"preferences": preferences, "groceries": groceries, "menu": menu}


def save_rating(recipe_id, rating):
    '''Save the user's rating for one dish.

    Args:
        recipe_id (int): The id of the recipe row.
        rating (int): 1 (dislike) to 5 (love it).
    '''
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("UPDATE recipes SET rating = ? WHERE id = ?", (rating, recipe_id))

    conn.commit()
    conn.close()

def get_recipe(recipe_id):
    
    '''
    Get one saved recipe(a dict) by its id(int),or None if the id does not exist.
    '''
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT data, rating FROM recipes WHERE id = ?", (recipe_id,))
    row = cursor.fetchone()
    conn.close()

    if row is None:            # no recipe with this id
        return None

    recipe = json.loads(row[0])   # turn JSON text into  dict
    recipe["rating"] = row[1]
    return recipe
    
def get_rating_summary():
    '''
    Get the dishes the family loved and disliked, from all past weeks.

    Returns:
        dict: "loved" (list[str]) for ratings 4-5,
            "disliked" (list[str]) for ratings 1-2.
    '''
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT dish, rating FROM recipes WHERE rating IS NOT NULL")
    rows = cursor.fetchall()
    conn.close()

    loved = []
    disliked = []
    for dish, rating in rows:
        if rating >= 4:
            loved.append(dish)
        elif rating <= 2:
            disliked.append(dish)

    return {"loved": loved, "disliked": disliked}
    

if __name__ == "__main__":
    init_db()

    # Test data, no Gemini call
    test_groceries = ["eggs", "tomatoes"]
    test_prefs = {"people": 3, "schedule": {"Monday": ["dinner"]}}
    test_menu = [
        {"day": "Monday", "meal": "dinner", "dish": "Tomato Egg Stir-fry",
         "ingredients": ["3 eggs", "2 tomatoes"],
         "steps": ["Beat the eggs.", "Stir-fry with tomatoes."],
         "time_minutes": 15},
    ]
    new_id = week_info(test_groceries, test_prefs, test_menu)
    print("Saved week id:", new_id)

    #  read everything back
    print("All weeks:", get_all_weeks())

    details = get_week_details(new_id)
    print("Preferences:", details["preferences"])
    print("Groceries:", details["groceries"])
    for recipe in details["menu"]:
        print(recipe["day"], recipe["meal"], recipe["dish"], "rating:", recipe["rating"])

    # Rate the first dish, then read again
    first_recipe_id = details["menu"][0]["recipe_id"]
    save_rating(first_recipe_id, 5)
    details = get_week_details(new_id)
    print("After rating:", details["menu"][0]["dish"], details["menu"][0]["rating"])