from bot.discord_bot import DiscordBot
from scraper.scraper import Scraper
from db.database import Database
import asyncio

DB_PATH = "alert_price.db"

async def scrape_task(scraper : Scraper):
    loop = asyncio.get_running_loop()
    
    try:
        while True:
            try:
                await loop.run_in_executor(None, scraper.extract_kabum_products_data)
                await loop.run_in_executor(None, scraper.save_data)
            except Exception as e:
                print(f"\033[32m[SCRAPER]\033[0m Scraping Error: {e}")
            await asyncio.sleep(12 * 60 * 60)
    except asyncio.CancelledError:
        print('\033[32m[SCRAPER]\033[0m Scrape Task Cancelled...')

async def main():
    db = Database(DB_PATH)
    scraper = Scraper(db)
    bot = DiscordBot(db)

    task = asyncio.create_task(scrape_task(scraper))

    try:
        await bot.start_bot()
    except Exception as e:
        print(f'\033[31m[MAIN]\033[0m Start Bot Error: {e}')
    finally:
        print('\033[31m[MAIN]\033[0m Closing Scraper...')
        scraper.close()
        task.cancel()
        await task

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(f"\033[31m[MAIN]\033[0m Manually Finalization")
