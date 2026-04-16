from django.shortcuts import render, get_object_or_404
from django.http import HttpRequest, HttpResponse, JsonResponse
from books.models import Book, Author, Category, Genre
from django.db.models import Q, QuerySet
from django.core.paginator import Paginator
from django.template.loader import render_to_string

# Book Details Page
def book_detail(request:HttpRequest, id):
    # book = get_object_or_404(Book, id=id)
    # Print All info related to the Book

    book:QuerySet = get_object_or_404(
        Book.objects.select_related('author', 'category').prefetch_related('genres'),
        id=id
    )
    return render(request, 'book_details.html', {'book': book})