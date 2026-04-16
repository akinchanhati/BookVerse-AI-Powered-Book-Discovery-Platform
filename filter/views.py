from django.shortcuts import render, get_object_or_404
from django.http import HttpRequest, HttpResponse, JsonResponse
from books.models import Book, Author, Category, Genre
from django.db.models import Q, QuerySet, Count
from django.core.paginator import Paginator
from django.template.loader import render_to_string
from ai_book_finder import utils
from urllib.parse import urlencode # For paginate filtered data using Ajax


# Search from Filter App
def filter_search(request:HttpRequest):
    search_element = request.POST.get('search_element')

    if not search_element:
        return JsonResponse({'error': 'Please Enter the Search element !'}, status=400)
    
    books = Book.objects.filter(
        Q(title__icontains=search_element) |
        Q(author__name__icontains=search_element) |
        Q(category__name__icontains=search_element) |
        Q(genres__name__icontains=search_element)
        ).distinct()
    
    heading_text= 'Search Result'
    html_string = render_to_string("partial/filter_result.html", {"page_obj": books})
    return JsonResponse({"page_obj": html_string, 'heading_text': heading_text}, status=200)
    # return render(request, 'books/filter_book.html', {'books': books})

def get_author_and_genre_by_category(request):
    category_id = request.GET.get('category_id')
    authors = Author.objects.filter(book__category_id=category_id).distinct().order_by('name')
    genres = Genre.objects.filter(book__category_id=category_id).distinct().order_by('name')
    # print(f'Author:- {authors}\nGenres:- {genres}')

    return JsonResponse({
        "authors": list(authors.values('id', 'name')),
        "genres": list(genres.values('id', 'name')),
    }, status=200)

def get_genre_by_author(request):
    category_id = request.GET.get('category_id')
    author_id = request.GET.get('author_id')
    if category_id and author_id:
        genres = Genre.objects.filter(
        book__author_id=author_id,
        book__category_id=category_id
    ).distinct().order_by('name')
        print(f'Genres:- {genres}')
        print(f'Genres_list:- {list(genres)}')
    elif author_id:
        genres = Genre.objects.filter(book__author_id=author_id).distinct().order_by('name')
        print(f'Genres_1:- {genres}')
    # return JsonResponse(list(genres.values('id', 'name')), safe=False)
    return JsonResponse({
        "genres": list(genres.values('id', 'name')),
    }, status=200)
 
def filter(request: HttpRequest):
    print(f'Request Method: {request.method}')
    categories = Category.objects.annotate(total_books=Count('book')).order_by('name')
    # categories = Category.objects.all().order_by('name')
    authors = Author.objects.all().order_by('name')
    genres = Genre.objects.all().order_by('name')

    # Use GET for everything (filters + pagination)
    category_id = request.GET.get('category')
    author_id = request.GET.get('author')
    genre_id = request.GET.get('genre')
    sort_by = request.GET.get('sort_by')

    # books = Book.objects.all().order_by('-created_at')
    books = Book.objects.all()

    if author_id:
        books = books.filter(author_id=author_id)

    if category_id:
        books = books.filter(category_id=category_id)

    if genre_id:
        books = books.filter(genres__id=genre_id).distinct()

    if sort_by == 'price_low':
        books = books.order_by('price')

    elif sort_by == 'price_high':
        books = books.order_by('-price')

    elif sort_by == 'latest':
        books = books.order_by('-created_at')

    elif sort_by == 'popular':
        books = books.order_by('-views')

    # Custom Paginate
    page_obj,page_index_range = utils.paginate_items(request,books)

    # Default Paginate
    # paginator = Paginator(books, 6)
    # page_number = request.GET.get('page')
    # page_obj = paginator.get_page(page_number)

    # Pass current query params (without page) to template for paginate with selected filter
    query_params = request.GET.copy()
    query_params.pop('page', None)

    context = {
        'page_obj': page_obj,
        'page_index_range': page_index_range,
        'query_params': query_params.urlencode(),
        'categories': categories,
        'authors': authors,
        'genres': genres,
        'selected_category': category_id,
        'selected_author': author_id,
        'selected_genre': genre_id,
    }

    # AJAX response
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        print('From Ajax')
        # html_string = render_to_string("filter_book.html", context)
        html_string = render_to_string("partial/filter_result.html", context)
        return JsonResponse({
            "page_obj": html_string,
            "heading_text": "Filter Result"
        })

    print('Page Render')
    context['heading_text'] = 'Latest Books'
    return render(request, 'filter_book.html', context)

def filter_my(request: HttpRequest):
    # Dropdown data
    authors = Author.objects.all().order_by('name')
    categories = Category.objects.all().order_by('name')
    genres = Genre.objects.all().order_by('name')

    # if request.method == 'GET':
        
    if request.method == 'POST':
        category_id = request.POST.get('category')

        author_id = request.POST.get('author')

        genre_id = request.POST.get('genre')
        
        sort_by = request.POST.get('sort_by')

        # Base queryset
        books = Book.objects.all().order_by('-created_at')

        # Apply filters
        if author_id:
            books = books.filter(author_id=author_id)

        if category_id:
            books = books.filter(category_id=category_id)

        if genre_id:
            books = books.filter(genres__id=genre_id)

        # if sort_by:
            # books = books.order_by(sort_by)

        print(f'Filtered Book:\n {books}')
        # Pagination
        paginator = Paginator(books, 6)  # 6 books per page
        page_number = request.POST.get('page')
        page_obj = paginator.get_page(page_number)

        context = {
            'page_obj': page_obj,
            'categories': categories,
            'authors': authors,
            'genres': genres,

            # Keep selected values (important for UI)
            'selected_category': category_id,
            'selected_author': author_id,
            'selected_genre': genre_id,
        }
        heading_text= 'Filter Result'
        html_string = render_to_string("partial/filter_result.html", {"page_obj": books})
        return JsonResponse({"page_obj": html_string, 'heading_text': heading_text}, status=200)
    
    books = Book.objects.all().order_by('-created_at')
    paginator = Paginator(books, 6)  # 6 books per page
    page_number = request.POST.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'heading_text': 'Latest Books',
        'page_obj': books,
        'categories': categories,
        'authors': authors,
        'genres': genres,
    }
    return render(request, 'filter_book.html', context)
