from datetime import date, datetime
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext

from bot.templates.messages import news_doesnt_exists, temp_take_data_error, view_news, nothink_to_view
from bot.kb.inline import mark

from utils.logger import logger
from utils.parsers.botParser import Parser

from db.user.dao import UserDAO
from db.news.dao import newsDataDAO



router = Router()

@router.message(F.text == "📬 News")
async def lookNews(message: types.Message, state: FSMContext):
    await message.answer("Собираю для вас новости... Пожалуйста, подождите.", show_alert=False)
    try:
        user = await UserDAO.find_one_or_none(tg_id=message.from_user.id)
        if not user:
            await message.answer("Скажи мне /start, чтобы зарегистрироваться)")
            return

        news = await newsDataDAO.find_all()
        existing_titles = [new.news_names for new in news] if news else []
        new_news = await Parser().parse("https://owen-russia.ru/novosti/", existing_titles)
        if new_news != []:
            for i, new_new in enumerate(new_news, 1):
                await newsDataDAO.add(id=len(news)+i,
                                      news = new_new["content"],
                                      news_names = new_new["title"],
                                      likes = [], dislikes = [],
                                      image_url = new_new["image_url"],
                                      date = new_new["date"] )

        news = await newsDataDAO.find_all()
        
        if not news:
            msg = await message.answer(news_doesnt_exists())
            await state.update_data(messages_to_delete=[msg.message_id])
            return

        products_map = {}
        
        current_data = await state.get_data()
        products_map = current_data.get('products_map', {})
        
        messages_to_delete = []
        for i, new in enumerate(news, 1):
            products_map[str(new.id)] = new.news

            if new.image_url:
                msg = await message.answer_photo(
                        photo=new.image_url
                    )
            
            msg = await message.answer(
                await view_news(new.news_names, new.news, new.likes, new.dislikes, new.date),
                parse_mode="Markdown",
                reply_markup=mark(str(new.id))
            )
            messages_to_delete.append(msg.message_id)

            if user.showed_news and i == max(user.showed_news):
                msg = await message.answer(nothink_to_view())
                messages_to_delete.append(msg.message_id)

            updated_showed_news = user.showed_news or []
            updated_showed_news.append(new.id)
            await UserDAO.update(
                    model_id=user.id,
                    showed_news=updated_showed_news
                )

    except Exception as e:
        logger.error(f"Ошибка в lookNews: {e}")
        await message.answer(temp_take_data_error())