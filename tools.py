
import requests

def get_blogs(query:str):
    url = f"https://blog-app-nextjs-zeta-taupe.vercel.app/api/category/{query}"

    try:
        response = requests.get(url,timeout=10)
        response.raise_for_status()
        data = response.json()
        titles = [post.get("title") for post in data]
        return titles
    except requests.exceptions.HTTPError as http_err:
        return http_err
    except requests.exceptions.RequestException as err:
        return err
    except ValueError as json_err:
        return None

def get_all_blogs():
    url = "https://blog-app-nextjs-zeta-taupe.vercel.app/api/posts"

    try:
        response = requests.get(url,timeout=10)
        response.raise_for_status()
        data = response.json()
        titles = [post.get("title") for post in data]
        return titles
    except requests.exceptions.HTTPError as http_err:
        return http_err
    except requests.exceptions.RequestException as err:
        return err
    except ValueError as json_err:
        return None




Available_tools = {"get_blogs(query:str)": get_blogs, "get_all_blogs()":get_all_blogs }


# print(get_blogs("programming"))