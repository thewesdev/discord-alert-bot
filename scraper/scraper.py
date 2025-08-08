from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver import ChromeOptions, ChromeService
from .parser import get_int_in_string, get_float_in_string
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from urllib.parse import urljoin
from db.database import Database
from selenium import webdriver 

KABUM_RELATIVE_LINKS = (
    "/ofertas/ofertadodia",
    "/promocao/PCGAMERBARATO",
    "/promocao/COMPUTADORBARATO",
    "/promocao/CELULARBARATO",
    "/promocao/NOTEBOOKBARATO",
    "/promocao/MONITORBARATO",
    "/promocao/PROCESSADORBARATO",
    "/promocao/PLACADEVIDEOEMPROMOCAO",
    "/promocao/CADEIRAEMPROMOCAO",
    "/promocao/SSDEMOFERTA",
    "/promocao/MEGAOFERTAS",
    "/promocao/MEGAPIX",
    "/promocao/MEGACOMBOS",
)
KABUM_URL = "https://kabum.com.br"
USER_AGENT = "KabumAlertPriceBot/1.0 (+https://github.com/thewesdev/kabum-alert-price-bot)"

class Scraper:
    def __init__(self, db : Database):
        self.db = db
        self.products = []
        self.options = ChromeOptions()
        self.options.add_argument(f"user-agent={USER_AGENT}")
        self.options.add_argument("--headless")
        self.driver = webdriver.Chrome(options=self.options)
        self.wait = WebDriverWait(self.driver, 180)

    def __get_kabum_target_urls(self):
        links = []

        for link in KABUM_RELATIVE_LINKS:
            links.append(urljoin(KABUM_URL, link))
        
        return links

    def __get_kabum_product_links(self):
        product_pages = self.__get_kabum_target_urls()
        product_links = []

        for page in product_pages:
            self.driver.get(page)
            product_elements = self.wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, '.productLink')))
            
            for product in product_elements:
                product_links.append(urljoin(KABUM_URL, product.get_attribute('href')))
            
        return product_links

    def extract_kabum_products_data(self):
        print('\033[32m[SCRAPER]\033[0m Starting Task...')
        print('\033[32m[SCRAPER]\033[0m Getting Kabum Product Links...')
        product_links : list[str] = self.__get_kabum_product_links()

        for link in product_links:
            if self.db.is_registered_product(link):
                print(f'\033[32m[SCRAPER]\033[0m Product Has Registred: {link[:60]}...')
                continue
            
            try:
                self.driver.get(link)
            except Exception as e:
                print(f'\033[32m[SCRAPER]\033[0m Get Page Error In Link: {link}\nError: {e}')

            try:
                title_element = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'h1')))
                image_url_element = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'img[loading="lazy"]')))
                pix_price_element = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'h4.text-4xl.text-secondary-500.font-bold.transition-all.duration-500')))
                b_bold_elements = self.wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'b.text-xs.font-bold.text-black-700')))
                installment_element = self.wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'b.text-xs.font-normal.text-black-700')))

                title : str = title_element.text
                image_url : str = image_url_element.get_attribute("src")
                text_pix_price : str = pix_price_element.text
                text_real_price : str = b_bold_elements[0].text
                text_discount_1x : str = b_bold_elements[2].text
                text_installment : str = installment_element[0].text
                
                pix_price_value : float = get_float_in_string(text_pix_price)
                real_price_value : float = get_float_in_string(text_real_price)
                discount_1x : int = get_int_in_string(text_discount_1x)
                installment : int = get_int_in_string(text_installment)

                self.products.append((link.strip(), title.strip(), image_url.strip(), pix_price_value, real_price_value, discount_1x, installment))
            except Exception as e:
                print(f'\033[32m[SCRAPER]\033[0m Scrape Data Error In Link: {link}\nError: {e}')
    
    def save_data(self):
        print('\033[32m[SCRAPER]\033[0m Saving Products...')
        self.db.add_products(products=self.products)
        print('\033[32m[SCRAPER]\033[0m Products Saved!')

    def close(self):
        print('\033[32m[SCRAPER]\033[0m Closing Scraper...')
        self.driver.quit()
        print('\033[32m[SCRAPER]\033[0m Scraper Closed!')
