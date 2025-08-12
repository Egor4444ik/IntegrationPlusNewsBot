
from sqlalchemy import select

from aiogram import Router, types, F

from utils.logger import logger

from db.news.dao import newsDataDAO
from bot.kb.inline import mark

from db.db import async_session_maker


router = Router()

async def __update_news_reaction(news_id: int, user_id: int, reaction_type: str) -> tuple:
    async with async_session_maker() as session:
        try:
            result = await session.execute(
                select(newsDataDAO.model)
                .where(newsDataDAO.model.id == news_id)
                .with_for_update()
            )
            news = result.scalars().first()
            
            if not news:
                return False, None, None
            
            new_likes = list(news.likes) if news.likes else []
            new_dislikes = list(news.dislikes) if news.dislikes else []
            
            target_list = new_likes if reaction_type == 'likes' else new_dislikes
            opposite_list = new_dislikes if reaction_type == 'likes' else new_likes
            
            if user_id in opposite_list:
                opposite_list.remove(user_id)
            
            if user_id in target_list:
                target_list.remove(user_id)
            else:
                target_list.append(user_id)
            
            news.likes = new_likes
            news.dislikes = new_dislikes
            
            session.add(news)
            await session.commit()
            
            return True, new_likes, new_dislikes
            
        except Exception as e:
            await session.rollback()
            logger.error(f"Error in __update_news_reaction: {e}")
            return False, None, None

@router.callback_query(F.data.startswith("like_"))
async def handle_like(callback: types.CallbackQuery):
    try:
        news_id = int(callback.data.split("_")[1])
        user_id = callback.from_user.id
        
        success, new_likes, new_dislikes = await __update_news_reaction(news_id, user_id, 'likes')
        
        if not success:
            await callback.answer("Ошибка при обработке лайка", show_alert=True)
            return
            
        if new_likes is None:
            await callback.answer("Новость не найдена", show_alert=True)
            return
            
        try:
            await callback.message.edit_reply_markup(
                reply_markup=mark(str(news_id), len(new_likes), len(new_dislikes))
            )
            await callback.answer("👍")
        except:
            await callback.answer("👍")
            
    except Exception as e:
        logger.error(f"Error in handle_like: {e}")
        await callback.answer("Произошла ошибка", show_alert=False)

@router.callback_query(F.data.startswith("dislike_"))
async def handle_dislike(callback: types.CallbackQuery):
    try:
        news_id = int(callback.data.split("_")[1])
        user_id = callback.from_user.id
        
        success, new_likes, new_dislikes = await __update_news_reaction(news_id, user_id, 'dislikes')
        
        if not success:
            await callback.answer("Ошибка при обработке дизлайка", show_alert=True)
            return
            
        if new_likes is None:
            await callback.answer("Новость не найдена", show_alert=True)
            return
            
        try:
            await callback.message.edit_reply_markup(
                reply_markup=mark(str(news_id), len(new_likes), len(new_dislikes))
            )
            await callback.answer("👎")
        except:
            await callback.answer("👎")
            
    except Exception as e:
        logger.error(f"Error in handle_dislike: {e}")
        await callback.answer("Произошла ошибка", show_alert=False)