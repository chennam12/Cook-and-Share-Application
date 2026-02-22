from .models import Recipe, Comment, Like
from django.utils.translation import gettext_lazy as _
from django.contrib import admin

# Register the Recipe model with relevant information
class RecipeAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'created_at', 'updated_at')
    search_fields = ('title', 'author__username')
    list_filter = ('created_at', 'author')
    ordering = ('-created_at',)

# Register the Comment model


class CommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'recipe', 'content', 'created_at')
    search_fields = ('user__username', 'recipe__title', 'content')
    list_filter = ('created_at', 'user')

# Register the Like model


class LikeAdmin(admin.ModelAdmin):
    list_display = ('user', 'recipe')
    search_fields = ('user__username', 'recipe__title')


# Register all the models in admin
admin.site.register(Recipe, RecipeAdmin)
admin.site.register(Comment, CommentAdmin)
admin.site.register(Like, LikeAdmin)
