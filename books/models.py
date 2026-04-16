from django.db import models

# Create your models here.
class Author(models.Model):
    name = models.CharField(max_length=200)
    dob = models.TextField(null=True,blank=True)
    nationality = models.CharField(max_length=100,blank=True)
    bio = models.TextField(blank=True)
    image = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    
class Category(models.Model):
    name = models.CharField(max_length=100,unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    

class Genre(models.Model):
    name = models.CharField(max_length=100,unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    
class Book(models.Model):
    title = models.CharField(max_length=300)
    author = models.ForeignKey(Author, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    genres = models.ManyToManyField(Genre, blank=True)
    description = models.TextField(blank=True)
    price = models.FloatField(null=True,blank=True)
    pages = models.IntegerField(null=True,blank=True)
    # published_year = models.DateField(blank=True)
    published_year = models.TextField(null=True, blank=True)
    source_link = models.URLField(null=True, blank=True)
    book_link = models.URLField(null=True, blank=True)
    cover_image = models.URLField(null=True, blank=True)
    popularity = models.IntegerField(default=0)
    rating_avg = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title