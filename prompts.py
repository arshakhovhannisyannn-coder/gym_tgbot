TEXTS = {
    "English": {
        "choose_language": "Choose your language:",
        "age": "Enter your age:",
        "height": "Enter your height (cm):",
        "weight": "Enter your weight (kg):",
        "activity": "Select your activity level:",
        "goal": "Select your goal:",
        "level": "Select your training level:",
        "gender": "Select your gender:",
        "muscle": "Which muscle group do you want to focus on?",
        "age_error": "Age must be a number.",
        "height_error": "Height must be a number.",
        "weight_error": "Weight must be a number.",
        "ai_error": "AI generation failed. Try again later."
    },
    "Armenian": {
        "choose_language": "Ընտրիր քո լեզուն՝",
        "age": "Մուտքագրիր քո տարիքը՝",
        "height": "Մուտքագրիր հասակը (սմ)՝",
        "weight": "Մուտքագրիր քաշը (կգ)՝",
        "activity": "Ընտրիր ակտիվության մակարդակը՝",
        "goal": "Ընտրիր քո նպատակը՝",
        "level": "Ընտրիր մարզման մակարդակը՝",
        "gender": "Ընտրիր սեռը՝",
        "muscle": "Ո՞ր մկանախմբի վրա ես ուզում կենտրոնանալ։",
        "age_error": "Տարիքը պետք է թիվ լինի։",
        "height_error": "Հասակը պետք է թիվ լինի։",
        "weight_error": "Քաշը պետք է թիվ լինի։",
        "ai_error": "AI գեներացիայի սխալ։ Փորձիր կրկին։"
    },
    "Russian": {
        "choose_language": "Выберите язык:",
        "age": "Введите ваш возраст:",
        "height": "Введите ваш рост (см):",
        "weight": "Введите ваш вес (кг):",
        "activity": "Выберите уровень активности:",
        "goal": "Выберите цель:",
        "level": "Выберите уровень подготовки:",
        "gender": "Выберите пол:",
        "muscle": "На какую группу мышц сделать акцент?",
        "age_error": "Возраст должен быть числом.",
        "height_error": "Рост должен быть числом.",
        "weight_error": "Вес должен быть числом.",
        "ai_error": "Ошибка генерации AI. Попробуйте позже."
    }
}


def build_prompt(data, calories, protein, fats, carbs):
    language = data["language"]

    return f"""
You are an elite professional fitness coach.

IMPORTANT:
- Respond ONLY in {language}.
- Use ONLY <b> HTML tags.
- No markdown.
- No emojis.

User Data:
Age: {data['age']}
Height: {data['height']} cm
Weight: {data['weight']} kg
Gender: {data['gender']}
Activity: {data['activity']}
Goal: {data['goal']}
Level: {data['level']}
Target Muscle: {data['muscle']}

Nutrition Targets:
Calories: {calories}
Protein: {protein}g
Fats: {fats}g
Carbs: {carbs}g

STRUCTURE:

<b>Personal Data</b>

<b>Workout Plan</b>
5 exercises formatted:
Exercise – sets x reps
Short tip.

<b>Diet Plan</b>
Breakfast
Lunch
Dinner
Snack
"""