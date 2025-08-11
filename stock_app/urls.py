from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ajouter_article,
    modifier_article,
    tableau_articles,
    accueil,
    ArticleViewSet,
)

router = DefaultRouter()
router.register(r'articles', ArticleViewSet, basename='article')

urlpatterns = [
    # Vues HTML
    path('', accueil, name='accueil'),
    path('articles/', tableau_articles, name='tableau_articles'),
    path('ajouter/', ajouter_article, name='ajouter_article'),
    path('modifier/<int:article_id>/', modifier_article, name='modifier_article'),
    
    # Routes API
    path('api/', include(router.urls)),
]