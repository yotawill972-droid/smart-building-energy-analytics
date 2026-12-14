# Smart Building — Analyse énergétique d'une maison passive

Projet Python réalisé à UniLaSalle Amiens (I3, parcours Énergie et Numérique).

## Données
- Maison passive de Stambruges (Belgique), jeu de données public *Appliances Energy Prediction* (UCI, Candanedo 2017, licence CC BY 4.0)
- 19 735 relevés toutes les 10 minutes, de janvier à mai 2016, 29 colonnes, 8 pièces

## Méthode
- Chargement manuel du CSV (sans pandas), nettoyage et contrôles de cohérence
- Statistiques manuelles, alertes confort et énergie
- NumPy : profils horaires, corrélations 9×9
- Matplotlib : profil horaire, analyse centrale, heatmap de corrélations

## Résultats
- Consommation des appareils faiblement corrélée aux températures (r ≈ 0,10 avec l'extérieur)
- Températures intérieures fortement corrélées entre pièces (r = 0,89)
- Pic de consommation vers 18 h

## Lancer
```bash
pip install numpy matplotlib
# placer energydata_complete.csv à côté du script
python smart_building.py
```
