import os
import argparse
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv

BASE_URL = "https://clc.li/api"


def count_clicks(token, link):
    api_url = f"{BASE_URL}/urls"
    headers = {"Authorization": f"Bearer {token}"}
    params = {"short": link}
    response = requests.get(api_url, headers=headers, params=params)
    response.raise_for_status()

    clicks_count = response.json()["data"]["clicks"]
    return clicks_count


def shorten_link(token, link):
    api_url = f"{BASE_URL}/url/add"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"url": link}
    response = requests.post(api_url, headers=headers, json=payload)
    response.raise_for_status()

    response_payload = response.json()
    url_components = urlparse(response_payload["shorturl"])
    short_url = f"{url_components.netloc}{url_components.path}"
    return short_url


def is_bitlink(token, link):
    api_url = f"{BASE_URL}/urls"
    headers = {"Authorization": f"Bearer {token}"}
    params = {"short": link}
    response = requests.get(api_url, headers=headers, params=params)
    response.raise_for_status()
    return "error" not in response.json()


def check_link(link):
    response = requests.get(link)
    response.raise_for_status()
    return response


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(
        description="Скрипт для получения сокращенной ссылки или статистики с помощью сервиса cli.li"
    )
    parser.add_argument(
        "link",
        help="URL-адрес для получения короткой ссылки или статистики",
    )
    args = parser.parse_args()
    link = args.link.strip()

    try:
        token = os.environ["CLC_LI_TOKEN"]

        check_link(link)
        if is_bitlink(token, link):
            clicks_count = count_clicks(token, link)
            print(f"По вашей ссылке перешли: {clicks_count}")
        else:
            short_link = shorten_link(token, link)
            print(f"Сокращенная ссылка: {short_link}")
    except KeyError as error:
        exit(f"Переменная окружения не существует: {error}")
    except requests.exceptions.InvalidURL as error:
        exit(f"Ошибка: URL адрес '{link}' некорректен: {error}")
    except requests.exceptions.MissingSchema as error:
        exit(f"Ошибка: В ссылке отсутствует протокол: {error}")
    except requests.exceptions.HTTPError as error:
        exit(f"Не удалось получить данные от сервиса clc.li: {error}")
    except requests.exceptions.RequestException as error:
        exit(f"Возникла ошибка: {error}")


if __name__ == "__main__":
    main()
