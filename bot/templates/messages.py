def welcome_message():
    return "Добро пожаловать в новостной канал ♈ Овен Энерго 🎉"

def news_doesnt_exists():
    return "Тут кто-то есть? Новостей ещё не было 🕯"

def nothink_to_view():
    return "И что ты тут не видел? 📭"

def temp_take_data_error():
    return "Потише-потише, вас много, а я одна, всех удволитворить не успеваю..."

def create_user_error():
    return "Напиши мне /start ещё раз через пару минут"

async def view_news(new_name, new, likes, dislikes, date):
    try: 
        likes_count = len(likes)
    except:
        likes_count = 0

    try: 
        dislikes_count = len(dislikes)
    except:
        dislikes_count = 0
    return f"💬 *{new_name}* \n\n {new} \n\n *От {date}.* \n\n Понравилось: {likes_count} 👍 людям, \n Не понравилось: {dislikes_count} 👎 людям."