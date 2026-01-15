from bs4 import BeautifulSoup
import requests
import pandas as pd


class Bea:
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/87.0.4280.88 Safari/537.36'
    }

    def __init__(self, response):
        self.response = response
        self.columns = ['About', 'Params', 'Price', 'Info', 'Link']
        self.df = pd.DataFrame(columns=self.columns)

    def search_inf(self, links):

        for item in links:
            # Извлекаем нужные данные
            about = item.find('div', class_='listing-item__about')
            params = item.find('div', class_='listing-item__params')
            prices = item.find('div', class_='listing-item__price-secondary')
            info = item.find('div', class_='listing-item__info')
            link = item.find('a', class_='listing-item__link').get('href')
            print(link)

            # Обрабатываем данные, если они существуют
            about_text = about.get_text(strip=True) if about else None
            params_text = params.get_text(strip=True) if params else None
            price_text = prices.get_text(strip=True) if prices else None
            info_text = info.get_text(strip=True) if info else None


            new_data = {
                'About': about_text,
                'Params': params_text,
                'Price': price_text,
                'Info': info_text,
                'Link': link
            }

            self.df = pd.concat([self.df, pd.DataFrame([new_data])], ignore_index=True)

            # Выводим или сохраняем данные
            print(
                f"About: {about_text}, Params: {params_text}, Prices: {price_text}, Info: {info_text}, link: {link}")

    def pages(self, base_url, num_end_page=0):
        page_number = 1

        while True:
            response = requests.get(base_url + str(page_number), headers=self.headers)
            response.encoding = response.apparent_encoding
            soup = BeautifulSoup(response.content, 'html.parser')
            # Проверяем, есть ли данные на странице
            items = soup.find_all('div', class_='listing-item__wrap')
            if not items or num_end_page == page_number:
                break  # Выходим из цикла, если записи закончились

            self.search_inf(items)

            page_number += 1  # Переходим к следующей странице
            print(page_number)

        self.df.to_csv('output.csv', index=False, encoding='utf-8-sig')

    def bea_soup(self, base_url):
        soup = BeautifulSoup(self.response.content, 'html.parser')
        self.pages(base_url)


def request_url(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/87.0.4280.88 Safari/537.36'
    }
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        print("Good")

    return response




if __name__ == "__main__":
    # url_mechanik = "https://cars.av.by/filter?transmission_type[0]=2"
    url_criteria = "https://cars.av.by/filter?year[min]=2000&year[max]=2012&price_usd[min]=1500&price_usd[max]=8000&transmission_type[0]=2&body_type[0]=3&body_type[1]=24&body_type[2]=2&body_type[3]=5&body_type[4]=26&body_type[5]=1&engine_type[0]=1&engine_type[1]=2&engine_type[2]=3&engine_type[3]=4&engine_type[4]=5&drive_type[0]=1&drive_type[1]=2&drive_type[2]=3&drive_type[3]=4&page=1"
    response = request_url(url_criteria)
    bea = Bea(response)
    bea.bea_soup(url_criteria)
