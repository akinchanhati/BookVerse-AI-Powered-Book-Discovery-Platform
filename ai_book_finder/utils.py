import requests
from books.models import Author, Book, Genre,Category
from django.utils.dateparse import parse_date
import json
from google import genai
import os
from django.core.paginator import Paginator


# LLAMA-3 Model
OLLAMA_URL = os.getenv('OLLAMA_URL')

# GENAI API KEY
gen_ai_secret = os.getenv('GEN_AI_API_KEY')
client = genai.Client(api_key=gen_ai_secret)

# Search Books from googleapis.com API
def search_google_books(query):
    url = f"https://www.googleapis.com/books/v1/volumes?q={query}"
    response = requests.get(url)
    data = response.json()
    books = []

    if "items" not in data:
        return books

    for item in data["items"]:
        volume = item["volumeInfo"]
        title = volume.get("title", "")
        authors = volume.get("authors", ["Unknown"])
        description = volume.get("description", "")
        source_link = volume.get("previewLink", "")
        image = ""

        if "imageLinks" in volume:
            image = volume["imageLinks"].get("thumbnail", "")

        books.append({
            "title": title,
            "author": authors[0],
            "description": description,
            "source_link": source_link,
            "cover": image,
        })
    return books

# Search by Author
def prompt_author(author):
    prompt = f"""
    You are a strict JSON generator API.

    Your task is to return ONLY valid JSON. No explanation, no markdown, no extra text.

    ⚠️ HARD RULES (MUST FOLLOW):
    1. Output MUST be valid JSON only.
    2. DO NOT add ```json or ``` or any text.
    3. DO NOT change key names.
    4. DO NOT add new keys.
    5. DO NOT skip any key.
    6. If value is unknown → use null.
    7. Maintain EXACT structure and key names.
    8. Price must be INTEGER only (INR, no symbols, no commas).
    9. Use consistent naming exactly as given.

    ---

    🔒 JSON SCHEMA (STRICT):

    {{
    "author_profile": {{
        "full_name": "string",
        "date_of_birth": "string",
        "nationality": "string",
        "biography": "string",
        "profile_image": "string"
    }},
    "book_list": [
        {{
        "title": "string",
        "author": "string",
        "category": "string",
        "genre": "string",
        "short_description": "string",
        "price_inr": 0,
        "number_of_pages": 0,
        "first_publication_year": 0,
        "source_url": "string",
        "book_url": "string",
        "cover_image_url": "string"
        }}
    ]
    }}

    ---

    🎯 TASK:

    Search for books written by the author: "{author}"

    Return data strictly in the above JSON schema.

    ---

    ⚠️ FINAL REMINDER:
    - Output ONLY JSON
    - Keys must match EXACTLY
    - price_inr must be integer (example: 499, not "₹499" or "499 INR")
    """
    return prompt

def prompt_author_old(author):
    prompt = f"""
    Act as a book database assistant.

    Search for books written by the author: {author}.

    Provide a short author profile (key = "author_profile") including:
    - Full name
    - Date of birth
    - Nationality
    - Short biography (5–6 lines)
    - profile image

    For each book, provide the following details (key = "book_list"):
    - Title
    - Author
    - category
    - Genre
    - Short description (3–5 sentences)
    - Estimated price (in INR if available)
    - Number of pages
    - First publication year
    - Source URL (direct link to the source)
    - Book URL (direct link to the book to preview)
    - Cover image URL (direct link to image)

    Format the output as a clean JSON array only, with the mentioned key.
    """
    return prompt

# Seach by book
def prompt_book(book):
    prompt = f"""
    Act as a book database assistant.

    Search for books by the book title: {book}.

    For each book, provide the following details,

    Provide a short author profile (key = "author_profile") including:
    - Full name
    - Date of birth
    - Nationality
    - Short biography (5–6 lines)
    - profile image

    For each book, provide the following details (key = "book_list"):
    - Title
    - Author
    - category
    - Genre
    - Short description (3–5 sentences)
    - Estimated price (in INR if available)
    - Number of pages
    - First publication year
    - Source URL (direct link to the source)
    - Book URL (direct link to the book to preview)
    - Cover image URL (direct link to image)

    Format the output as a clean JSON array only, with the mentioned key.
    """
    return prompt
    

# Search by LLAMA-3 Local Model
def search_llama3_books(search_element):
    prompt = prompt_author(search_element)
    # print(prompt)
    if prompt:
        payload = {
        "model": "llama3",
        "prompt": prompt,
        "stream": False
        }

        try:
            response = requests.post(OLLAMA_URL, json=payload)
            print(f'Response:\n {response}')

            if response.status_code == 200:
                data = response.json()
                print(f'JSON Response:\n {data}')
                print(f'\nResponse Data:\n {data.get("response", "")}')
                return data.get("response", "")
            else:
                return f"Error: {response.status_code}"
            # return response.text
        except Exception as e:
            print(f'LLAMA-3 Error: {e}')
            return None

# Search by Gen AI
def search_genai_books(search_element):
    prompt = prompt_author(search_element)
    # print(prompt)
    if prompt:
        try:
            response = client.models.generate_content(
                model="gemini-3-flash-preview",
                contents=prompt
            )
            print(f'Response:\n {response}')
            print(f'\nResponse.Text:\n {response.text}')
            return response.text
        except Exception as e:
            print(f'GenAI Error: {e}')
            return None

# Save Response in Database
def save_books_to_db(api_response):

    author_info = api_response.get("author_profile", {})
    book_list = api_response.get("book_list", [])

    # 1. Create / Get Author
    author, _ = Author.objects.get_or_create(
        name=author_info.get("full_name"),
        defaults={
            "dob": author_info.get("date_of_birth"),
            "nationality": author_info.get("nationality"),
            "bio": author_info.get("biography"),
            "image": author_info.get("profile_image"),
        }
    )
    if author: print(f'Author Added: {author_info.get("full_name")}')

    # 3. Loop Books
    for book in book_list:
       
        # Create Category
        book_category = book.get("category")
        
        if book_category:
            if "/" in book_category:
                category_name = book_category.split("/")[0].strip()
            elif "&" in book_category:
                category_name = book_category.split("&")[0].strip()
            else:
                category_name = book_category
        else:
            category_name = "General"

        # Check Unique
        category = Category.objects.filter(name=category_name).first()
        if not category:
            category = Category.objects.create(name=category_name)
            print(f"Category created: {category_name}")
        else:
            print(f"Category: {category_name} already exists")

        # --- Clean price ---
        price_value = None
        price_response = book.get("price_inr", "")
        if isinstance(price_response, int):
            price_value = price_response
        elif isinstance(price_response, str):
            price_response = price_response.replace("₹", "").replace(",", "").strip()
            price_value = int(price_response) if price_response.isdigit() else None
                
        db_book, created = Book.objects.get_or_create(
            title=book.get("title"),
            author=author,
            defaults={
                "category": category,
                "description": book.get("short_description"),
                "price": price_value,
                "pages": book.get("number_of_pages"),
                "published_year": book.get("first_publication_year"),
                "source_link": book.get("source_url"),
                "book_link": book.get("book_url"),
                "cover_image": book.get("cover_image_url"),
            }
        )

        if db_book:
            print(f'Book Added: {book.get("title")}')

            # 4. Handle Genres (ManyToMany)
            genres = book.get("genre", "")

            if genres:
                for g in genres.split("/"):
                    g = g.strip()
                    genre_obj, _ = Genre.objects.get_or_create(name=g)
                    db_book.genres.add(genre_obj)
        else:
             print(f'Book Already Exist: {book.get("title")}')


# For Paginate Items (Filter, Search)
def paginate_items(request,items):
    items_per_page = os.getenv('ITEM_PER_PAGE')
    paginator = Paginator(items,items_per_page)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    index_count:int = int(os.getenv('INDEX_COUNT'))
    qty = 0
    page_index_range = []

    current_page = page_obj.number
    total_page = paginator.num_pages

    if current_page - index_count <= 0:
        start = 1
        qty = abs(current_page - index_count)+1
    else:
        start = current_page - index_count

    if current_page + index_count + qty > total_page:
        end = total_page
        if total_page - (2 * index_count) > 0:
            start = total_page - (2 * index_count)
        else:
            start = 1
    else:
        end = current_page + index_count + qty

    # Type-1: creates a range object and then converts it directly into a list for iterate
    page_index_range:list = list(range(start,end+1))

    # Type-2
    # for page in range(start,end+1):
    #     page_index_range.append(page)

    # print(current_page,total_page,page_index_range)

    return page_obj,page_index_range


# --- Create Book ---
# db_book = Book.objects.create(
#     title = book.get("title"),
#     author = author,
#     category = category,
#     description = book.get("short_description"),
#     price = price_value,
#     pages = book.get("number_of_pages"),
#     published_year = book.get("first_publication_year"),
#     source_link = book.get("source_url"),
#     book_link = book.get("book_url"),
#     cover_image = book.get("cover_image_url"),
#     )