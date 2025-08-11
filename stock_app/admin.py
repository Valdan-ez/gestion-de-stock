from django.contrib import admin
from .models import Article
from simple_history.admin import SimpleHistoryAdmin

@admin.register(Article)
class ArticleAdmin(SimpleHistoryAdmin):
    list_display = ('nom', 'statut', 'quantite_disponible', 'quantite_seuil')