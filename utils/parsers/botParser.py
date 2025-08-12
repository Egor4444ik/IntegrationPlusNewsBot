from playwright.async_api import async_playwright

from utils.parsers.browserLauncher import ChromeBrowserLauncher
from utils.parsers.parserConfig import ParserConfig
from utils.parsers.parserResult import ParsingData

from utils.logger import logger
from utils.removingHtmlTags import remove_html_tags

class Parser:
    async def parse(self, news_list_url, existing_titles):
        result = ParsingData.result(ParserConfig.CURRENT_TIMESTAMP)
        logger.info("Starting parser")
        
        async with async_playwright() as p:
            browser = None
            try:
                # 1. Запускаем браузер с увеличенными таймаутами
                browser, context = await ChromeBrowserLauncher.launch(p)
                page = await context.new_page()
                
                # 2. Устанавливаем увеличенные таймауты для страницы
                page.set_default_timeout(60000)
                
                # 3. Переходим на страницу с новостями
                logger.info("Navigating to news list page")
                await page.goto(
                    news_list_url, 
                    wait_until="domcontentloaded",
                    timeout=90000
                )
                
                # 4. Собираем все ссылки на новости
                logger.info("Collecting news links")
                news_links = await self.__get_news_links(page, existing_titles)
                
                if not news_links:
                    logger.warning("No news links found")
                    return result["new_data"]
                
                # 5. Обрабатываем каждую новость
                for i, news_url in enumerate(news_links, 1):
                    logger.info(f"Processing news {i}/{len(news_links)}: {news_url}")
                    
                    try:
                        news_data = await self.__parse_single_news(context, news_url, existing_titles)
                        if news_data and news_data != "already exist":
                            result["new_data"].append(news_data)
                        elif news_data and news_data == "already exist":
                            logger.info(f"News {i} already exist")
                            break
                    except Exception as e:
                        logger.error(f"Failed to parse news {i}: {str(e)}")
                
                result["success"] = True
                logger.info(f"Successfully parsed {len(result['new_data'])} news items")
                
            except Exception as e:
                logger.error(f"Parser error: {str(e)}")
                result["success"] = False
                
            finally:
                if browser:
                    await browser.close()
        
        return result["new_data"]

    async def __get_news_links(self, page, existing_titles, max_pages=10):
        """Собираем ссылки, пока есть новые новости или не достигнем max_pages"""
        all_links = []
        current_page = 1
        stop_parsing = False
        
        try:
            while current_page <= max_pages and not stop_parsing:
                logger.info(f"Обрабатываем страницу {current_page}")
                
                # Ждем загрузки контента
                await page.wait_for_selector('a.vld-news____foot-a', timeout=30000)
                
                # Собираем ссылки и заголовки
                news_items = await page.eval_on_selector_all(
                    'a.vld-news____foot-a',
                    '''elements => elements.map(el => ({
                        href: el.href,
                        title: el.querySelector('h3')?.innerText.trim() || ''
                    }))'''
                )
                
                # Фильтруем и проверяем на дубликаты
                new_links = []
                for item in news_items:
                    if item['href'] and "novosti" in item['href']:
                        if item['title'] not in existing_titles:
                            new_links.append(item['href'])
                        else:
                            logger.info(f"Найдена уже известная новость: {item['title']}")
                            stop_parsing = True
                            break
                
                if not new_links:
                    break
                    
                all_links.extend(new_links)
                
                # Пытаемся найти кнопку следующей страницы
                next_page_btn = await page.query_selector(f'a.page-numbers:not(.current):text("{current_page + 1}")')
                if not next_page_btn:
                    next_page_btn = await page.query_selector('a.next.page-numbers')
                    
                if not next_page_btn:
                    break
                    
                # Переходим на следующую страницу
                await next_page_btn.click()
                await page.wait_for_load_state("networkidle", timeout=30000)
                current_page += 1
                
            return all_links
            
        except Exception as e:
            logger.error(f"Ошибка при получении ссылок: {str(e)}")
            return all_links

    async def __parse_single_news(self, context, news_url, existing_titles):
        """Парсим отдельную новость"""
        news_page = await context.new_page()
        try:
            # 1. Переходим на страницу новости
            await news_page.goto(
                news_url,
                wait_until="domcontentloaded",
                timeout=60000
            )
            
            # 2. Ждем загрузки основных элементов
            await news_page.wait_for_selector('h1.entry-title', state="visible", timeout=30000)
            
            # 3. Собираем данные
            title = (await news_page.locator('h1.entry-title').text_content()).strip()

            if title not in existing_titles:

                date = (await news_page.locator('time.entry-date').first.text_content()).strip()

                content = (await news_page.locator('div.entry-content.single-content').inner_html()).strip()
                content = remove_html_tags(content)
                while "\n\n" in content:
                    content= content.replace("\n\n", "\n")

                image = await news_page.locator('div.post-thumbnail-inner img').get_attribute('src')

                return {
                    'title': title,
                    'date': date,
                    'content': content,
                    'image_url': image,
                    'url': news_url
                }
        
            return "already exist"
            
        except Exception as e:
            logger.error(f"Error parsing news page {news_url}: {str(e)}")
            return None
            
        finally:
            await news_page.close()