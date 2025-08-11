from django.shortcuts import get_object_or_404, redirect, render
from django import forms
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from .models import Article, HistoriqueModification
from .serializers import ArticleSerializer

# Vues HTML
def tableau_articles(request):
    articles = Article.objects.all()
    return render(request, 'stock_app/tableau.html', {'articles': articles})

def accueil(request):
    return redirect('tableau_articles')

class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        exclude = ['statut']
        fields = '__all__'

def modifier_article(request, article_id):
    article = get_object_or_404(Article, id=article_id)
    if request.method == 'POST':
        form = ArticleForm(request.POST, instance=article)
        if form.is_valid():
            form.save()
            return redirect('tableau_articles')
    else:
        form = ArticleForm(instance=article)
    return render(request, 'stock_app/modifier.html', {'form': form})

def ajouter_article(request):
    if request.method == 'POST':
        form = ArticleForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('tableau_articles')
    else:
        form = ArticleForm()
    return render(request, 'stock_app/ajouter.html', {'form': form})

# API avec ViewSet
class ArticleViewSet(viewsets.ModelViewSet):
    queryset = Article.objects.all()
    serializer_class = ArticleSerializer
    permission_classes = [AllowAny]


    @action(detail=True, methods=['put'], url_path='increment-quantity')
    def increment_quantity(self, request, pk=None):
        try:
            article = self.get_object()
            print(f"IncRémentation de l'article ID: {pk}")
            article.quantite_disponible += 1
            article.save()
            HistoriqueModification.objects.create(
                article=article,
                action='ajout',
                quantite_modifiee=1,
                utilisateur=request.user.username if request.user.is_authenticated else 'Anonymous',
            )
            return Response({
                'quantite_disponible': article.quantite_disponible,
                'statut': article.statut,
                'statut_display': article.get_statut_display()
            }, status=status.HTTP_200_OK)
        except Exception as e:
            print(f"Erreur lors de l'incrémentation: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['put'], url_path='decrement-quantity')
    def decrement_quantity(self, request, pk=None):
        try:
            article = self.get_object()
            print(f"Décrémentation de l'article ID: {pk}")
            if article.quantite_disponible > 0:
                article.quantite_disponible -= 1
                article.save()
                HistoriqueModification.objects.create(
                    article=article,
                    action='retrait',
                    quantite_modifiee=1,
                    utilisateur=request.user.username if request.user.is_authenticated else 'Anonymous',
                )
                return Response({
                    'quantite_disponible': article.quantite_disponible,
                    'statut': article.statut,
                    'statut_display': article.get_statut_display()
                }, status=status.HTTP_200_OK)
            return Response({'error': 'Quantité déjà à 0'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            print(f"Erreur lors de la décrémentation: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        modifications = HistoriqueModification.objects.filter(article=instance).values(
            'utilisateur', 'action', 'quantite_modifiee', 'date_modification'
        ).order_by('-date_modification')
        return Response({
            **serializer.data,
            'modifications': list(modifications),
        })