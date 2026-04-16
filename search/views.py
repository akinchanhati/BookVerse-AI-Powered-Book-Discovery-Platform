from django.shortcuts import render
from django.http import HttpRequest, HttpResponse, JsonResponse
from books.models import Book
from ai_book_finder import utils
from django.db.models import Q, QuerySet
import json
from django.template.loader import render_to_string
import os

# Create your views here.

def search_view(request):
    search_by = request.POST.get('search_by').strip()
    model = request.POST.get('model')
    search_element = request.POST.get('search_element')
    print(f'Inside Search_view:\n {search_by,model,search_element}')
    books = []

    # Validate Input
    # if not all([search_by, model, search_element]):
    #     return JsonResponse({'error': 'All fields are required!'}, status=400)
    if not search_by:
        return JsonResponse({'error': 'Please Select the Search option !'}, status=400)
    if not model:
        return JsonResponse({'error': 'Please Select the AI Model !'}, status=400)
    if not search_element:
        return JsonResponse({'error': 'Please Enter the Search element !'}, status=400)
    
    # STEP 1.1 — search in DB by Author
    if search_by == 'author':
        books = Book.objects.filter(author__name__icontains=search_element).order_by('-created_at')[:8]
    # STEP 1.2 — search in DB by Book title
    # elif search_by == 'book':
    #     books = Book.objects.filter(title__icontains=search_element)
    # STEP 1.3 — search in DB by book and author
    elif search_by == 'all':
        books = Book.objects.filter(
            Q(author__name__icontains=search_element) |
            Q(title__icontains=search_element)
            ).order_by('?')[:8]
        # Use for Random Selection: .order_by('?')

    # Return Response If Found in Database   
    if books.exists():
        print(f'Book List:\n {books}')
        html_string = render_to_string("partial/search_result.html", {"page_obj": books})
        
        return JsonResponse({"books": html_string}, status=201)     # With out Message
        # return JsonResponse({"books": html_string, "message": "Book Found from Database"}, status=201)

    # STEP 2 — if not found in database → AI    (if not books.exists():)
    else:
        if search_by == 'all':
            return JsonResponse({"error": "No results found in the database. Please select 'Author' to search using AI."}, status=400 )
        elif search_by == 'author':
            if model == 'llama3':
                print('LLAMA-3')
                response = utils.search_llama3_books(search_element)
                
                if not response:
                    return JsonResponse({"error": "Currently experiencing some issue from this model. Please try again later."}, status=400)
                
                # Clean Response
                response = response.strip()
                if response.startswith("```"):
                    response = response.replace("```json", "").replace("```", "").strip()
                print(f'From View Clean Response : \n {response}')

                try:
                    data = json.loads(response) # convert to dict
                    print(f'After JSON.Load : \n {data}')
                except Exception as e:
                    print("JSON ERROR:", e)
                    return JsonResponse({"error": "Invalid JSON Response from this model. Please try again later."}, status=400)
                        
                if data:
                    try:
                        utils.save_books_to_db(data)
                        # Fetch Actual author name prvide by model.
                        author_name = data.get("author_profile", {}).get("full_name")   # If "author_profile" exists → works normally. If not → {} is used → .get("full_name") returns None safely
                        books:QuerySet = Book.objects.filter(author__name__icontains=author_name)
                    except Exception as e:
                        print(f'DB Insert Error:\n {e}')    # DB Insert Error
                        return JsonResponse({"error": "Book Not stored in Database, Try Again"}, status=400)
                    
                    html_string = render_to_string("partial/search_result.html", {"books": books})
                    return JsonResponse({"books": html_string, "message": "Book Found"}, status=201)
                else:
                    return JsonResponse({"error": "No results found. Try a different author..."}, status=400 )
        
            elif model == 'genai':
                print('GenAI')
                response = utils.search_genai_books(search_element)
                
                if not response:
                    return JsonResponse({"error": "Currently experiencing some issue from this model. Please try again later."}, status=400)
                
                # Clean Response
                response = response.strip()
                if response.startswith("```"):
                    response = response.replace("```json", "").replace("```", "").strip()
                print(f'From View Clean Response : \n {response}')

                try:
                    data = json.loads(response) # convert to dict
                    print(f'After JSON.Load : \n {data}')
                except Exception as e:
                    print("JSON ERROR:", e)
                    return JsonResponse({"error": "Invalid JSON Response from this model. Please try again later."}, status=400)
                        
                if data:
                    try:
                        utils.save_books_to_db(data)
                        # Fetch Actual author name prvide by model.
                        author_name = data.get("author_profile", {}).get("full_name")   # If "author_profile" exists → works normally. If not → {} is used → .get("full_name") returns None safely
                        books:QuerySet = Book.objects.filter(author__name__icontains=author_name)
                    except Exception as e:
                        print(f'DB Insert Error:\n {e}')    # DB Insert Error
                        return JsonResponse({"error": "Book Not stored in Database, Try Again"}, status=400)
                    
                    html_string = render_to_string("partial/search_result.html", {"books": books})
                    return JsonResponse({"books": html_string, "message": "Book Found"}, status=201)
                
                else:
                    return JsonResponse({"error": "No results found. Try a different author..."}, status=400 )
          