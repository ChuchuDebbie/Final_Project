'''
Description: Asks the user about their preferences(flavor, cooking, nutrition needs,etc).And stores the info in a dictionary for later use.
'''
def describe_preferences(preferences):
    '''turn the user preferences into text format for the Gemini prompt'''
    answers=[
        f"number of people:{preferences['people']}",
        f" average cooking time per day:{preferences['time']} minutes",
    ]
    #cooking schedule: which meals on which days
    for day,meals in preferences['schedule'].items():
        answers.append(f'{day}:{', '.join(meals)}')
        
 # Optional preferences: use .get() so a missing key does not crash
    if preferences.get('time'):
        answers.append(f"maximum cooking time per meal: {preferences['time']} minutes")
    if preferences.get('cuisine'):
        answers.append(f"preferred cuisine: {preferences['cuisine']}")
    if preferences.get('avoid'):
        answers.append(f"foods to avoid: {preferences['avoid']}")
    if preferences.get('kidsfriendly'):
        answers.append("the meals should be kid-friendly")
    if preferences.get('cooking method'):
        answers.append(f"preferred cooking methods: {', '.join(preferences['cooking method'])}")
    if preferences.get('leftovers'):
        answers.append(f"leftover ingredients from last week (use these FIRST, in the first 2-3 days): {preferences['leftovers']}")
    if preferences.get('loved'):
        answers.append(f"family loved these dishes (you may repeat or make similar ones): {', '.join(preferences['loved'])}")
    if preferences.get('disliked'):
        answers.append(f"family did NOT like these dishes (avoid them and similar ones): {', '.join(preferences['disliked'])}")

    return ','.join(answers)
    

if __name__== '__main__':
    my_preferences={
        'schedule':{
            'Monday':['dinner'],
            'Tuesday':['dinner'],
            'Saturday':['lunch','dinner'],
            'Sunday':['lunch','breakfast','dinner']
        },
        'people':2,
        'time':30,
        'cuisine':'Chinese',
        'avoid':['peanuts','shellfish'],          
        'kidsfriendly':True,
        'cooking_method':['stir-fry','steam','oven','stew'],
    }
    text=describe_preferences(my_preferences)
    print(text)