from rest_framework import serializers
from .models import Article, HistoriqueModification

class HistoricalArticleSerializer(serializers.ModelSerializer):
    history_user = serializers.CharField(source='history_user.username', allow_null=True, read_only=True)
    class Meta:
        model = Article.history.model
        fields = ['nom', 'quantite_disponible', 'quantite_seuil', 'statut', 'history_date', 'history_user']

class HistoriqueModificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = HistoriqueModification
        fields = ['action', 'quantite_modifiee', 'date_modification', 'utilisateur']

class ArticleSerializer(serializers.ModelSerializer):
    history = serializers.SerializerMethodField()
    modifications = HistoriqueModificationSerializer(many=True, read_only=True)

    class Meta:
        model = Article
        fields = '__all__'
        read_only_fields = ['statut']

    def get_history(self, obj):
        historical_records = obj.history.all()
        serializer = HistoricalArticleSerializer(historical_records, many=True)
        return serializer.data