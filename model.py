

from dotenv import load_dotenv
import os
import requests
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

# Load environment variables from .env file
load_dotenv()


@tool
def get_blogs(query: str) -> str:
    """Fetch blogs by category. Takes a category query string as input."""
    url = f"https://blog-app-nextjs-zeta-taupe.vercel.app/api/category/{query}"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        titles = [post.get("title") for post in data]
        return f"Found {len(titles)} blogs: {', '.join(titles)}" if titles else "No blogs found"
    except requests.exceptions.HTTPError as http_err:
        return f"HTTP Error: {http_err}"
    except requests.exceptions.RequestException as err:
        return f"Request Error: {err}"
    except ValueError as json_err:
        return f"JSON Error: {json_err}"


@tool
def get_all_blogs() -> str:
    """Fetch all available blogs from the database. Takes no arguments."""
    url = "https://blog-app-nextjs-zeta-taupe.vercel.app/api/posts"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        titles = [post.get("title") for post in data]
        return f"Found {len(titles)} blogs: {', '.join(titles)}" if titles else "No blogs found"
    except requests.exceptions.HTTPError as http_err:
        return f"HTTP Error: {http_err}"
    except requests.exceptions.RequestException as err:
        return f"Request Error: {err}"
    except ValueError as json_err:
        return f"JSON Error: {json_err}"

@tool
def get_blogs_content(query:str) -> str:
    """Fetch all available blogs from the database. Takes no arguments."""
    url = "https://blog-app-nextjs-zeta-taupe.vercel.app/api/posts"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        if query:  # filter blogs based on query
            content = [
                f"Title: {post.get('title')}\nContent: {post.get('content')}"
                for post in data
                if query.lower() in post.get('title', '').lower() 
                or query.lower() in post.get('content', '').lower()
            ]

        return "\n\n---\n\n".join(content) if content else "No matching blogs found."
    except requests.exceptions.HTTPError as http_err:
        return f"HTTP Error: {http_err}"
    except requests.exceptions.RequestException as err:
        return f"Request Error: {err}"
    except ValueError as json_err:
        return f"JSON Error: {json_err}"






tools = [get_all_blogs, get_blogs, get_blogs_content]

# ---- Initialize Gemini Model ----
llm = ChatOpenAI(
    openai_api_key=os.getenv("OPENAI_API_KEY_GEMINI"),
    model="gemini-2.5-flash",
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    temperature=0
)

# ---- Create Agent using LangGraph ----
# In LangChain 1.0.0, create_react_agent is in langgraph.prebuilt
agent_executor = create_react_agent(
    model=llm,
    tools=tools
    )


def model(query:str):
      # LangGraph agents use a different invocation pattern
        result = agent_executor.invoke(
            {"messages": [("human", query)]}
        )
        
        # Extract the final answer from messages
        final_message = result["messages"][-1]
        # print("\n✅ Final Answer:", final_message.content)
        return final_message.content


# ---- Run ----
# if __name__ == "__main__":
#     try:
#       model()
        
#     except Exception as e:
#         print(f"\n❌ Error occurred: {e}")
#         import traceback
#         traceback.print_exc()