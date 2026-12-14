"""
File:gemini_client.py
Author: Chujun Zhang
Description: talks to the Gemini API.
"""

import os
import json
from google import genai
from preferences import describe_preferences

MODEL_NAME = "gemini-3.5-flash"

# connect to the Gemini API
client= genai.Client(api_key=os.environ['GEMINI_API_KEY'])

def generate_weekly_menu(groceries,preferences):
    '''generate a weekly menu based on the groceries and user preferences'''
    
    grocery_text=','.join(groceries)
    total_meals= sum(len(meals) for meals in preferences['schedule'].values())
    
    prompt=f'''plan home-cooked meals for this week (days selected by user) based on the following groceries:{grocery_text},preferences:{describe_preferences(preferences)} , create exactly {total_meals} recipes : one for each meal on each cooking day only on the schedule. Return in a json format like this 
    [
        
        {{'day':'Monday',
          'meal':'dinner',
          'dish':'dish name',
          'serving_size':2,
          'ingredients':['ingredient and amount],
          'minutes_to_cook': 20,
          'instructions':'step 1',step 2'],
          'calories_per_serving': 200
          'nutrition_highlights': ['high in protein','low in sodium','good source of fiber','omega-3','high in vitamin C','immune boosting']}}
]
'''
       
    response=client.models.generate_content(
           model=MODEL_NAME,
           contents=prompt,
           config={'response_mime_type':'application/json'} #requiring only json response
           
    )   
    menu=json.loads(response.text)
    return menu
   
   # for testing
if __name__== '__main__':
   my_groceries=['chicken breast','broccoli','brown rice','olive oil','garlic','lemon']
   test_preferences={
        'schedule':{
            'Monday':['dinner'],
            'Tuesday':['dinner'],
            'Saturday':['lunch','dinner'],
            'Sunday':['lunch','breakfast','dinner']
        },
        'people':2,
        'time':30,
        'cuisine':'Chinese',
        'avoid':'peanuts,shellfish',          
        'kidsfriendly':True,
        'cooking_method':['stir-fry','steam','oven','stew'],
    }
   menu=generate_weekly_menu(my_groceries,test_preferences)
   for recipe in menu:
       day=recipe['day']
       dish=recipe['dish']
       meal=recipe['meal']
       mins=recipe['minutes_to_cook']
       indredients=recipe['ingredients']
       instructions=recipe['instructions']
       calories=recipe['calories_per_serving']
       nutrition=recipe['nutrition_highlights']
       print(f'{day} {meal}: {dish}, {mins} minutes, ingredients: {indredients}, instructions: {instructions}, calories per serving: {calories}, nutrition highlights: {nutrition}')