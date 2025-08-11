from django.db import models
from simple_history.models import HistoricalRecords

class Article(models.Model):
    STATUT_CHOICES = [
        ('en_stock', 'En stock'),
        ('limite', 'Stock limité'),
        ('rupture', 'Rupture'),
    ]

    nom = models.CharField(max_length=100) #nom, description, quantite_seuil, quantite_disponible, statut
    description = models.TextField()
    quantite_seuil = models.PositiveIntegerField()
    quantite_disponible = models.PositiveIntegerField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, blank=True)

    def calculer_statut(self):
        if self.quantite_disponible == 0:
            return 'rupture'
        elif self.quantite_disponible < self.quantite_seuil:
            return 'limite'
        else:
            return 'en_stock'
        
    
    history = HistoricalRecords()  #  L'ajout clé pour l'historique
    

    def save(self, *args, **kwargs):
        self.statut = self.calculer_statut()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nom
    

class HistoriqueModification(models.Model):
    ACTION_CHOICES = [
        ('ajout', 'Ajout'),
        ('retrait', 'Retrait'),
    ]
    
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='modifications')
    action = models.CharField(max_length=9, choices=ACTION_CHOICES)
    quantite_modifiee = models.IntegerField()
    date_modification = models.DateTimeField(auto_now_add=True)
    utilisateur = models.CharField(max_length=100)  # Ou tu peux utiliser un champ User si tu veux gérer les utilisateurs

    def __str__(self):
        return f"{self.action} de {self.quantite_modifiee} pour {self.article.nom} le {self.date_modification}"