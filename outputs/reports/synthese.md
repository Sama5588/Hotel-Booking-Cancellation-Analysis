# Synthèse : annulations de réservations hôtelières

## Ce que les données montrent

1. **37,0 % des réservations sont annulées**, ou 27,5 % si l'on retire les 31 994 lignes identiques à une autre. Le fichier ne permet pas de dire laquelle des deux lectures est la bonne.
2. **86 % des annulations tombent plus d'une semaine avant l'arrivée.** La valeur annulée, 16,7 M€, est donc un plafond. Les annulations tardives, plus difficiles à revendre, pèsent 2,0 M€.
3. **Le délai est le signal le plus régulier** : le taux monte à chaque palier, dans les deux hôtels.
4. **Le tarif non remboursable est annulé à 99,4 %.** C'est l'inverse de l'hypothèse de départ. Ces dossiers forment une population à part, à éclaircir avec l'hôtel.
5. **Un modèle testé sur une année future trie correctement le risque** (AUC de 0,77), mais il sous-estime le volume total d'annulations.

## Recommandations, par ordre de priorité

| Priorité | Action | Comment savoir si ça marche |
|---|---|---|
| 1 | Éclaircir avec l'hôtel les lignes identiques et le tarif non remboursable | Règle d'enregistrement documentée |
| 2 | Tester la reconfirmation ciblée pendant trois mois, sur des clients tirés au sort parmi les 20 % les plus risqués | Écart de taux d'annulation entre contactés et non contactés |
| 3 | Recueillir les préférences du client juste après la réservation | Même test, sur les réservations sans demande |
| 4 | Donner un avantage à la réservation directe plutôt qu'une remise | Part du direct, revenu net par canal |
| 5 | Réentraîner le modèle chaque trimestre | AUC, écart entre taux prédit et réel |

## Impact estimé de la reconfirmation ciblée

Arrivées de janvier à août 2017, 20 % des réservations traitées. Seul le ciblage est mesuré ; le reste est supposé.

| Scénario | Annulations évitées | Gain net |
|---|---|---|
| Prudent | 236 | −5 700 € |
| Central | 473 | +113 800 € |
| Optimiste | 945 | +382 500 € |

Dans le cas prudent, la démarche perd de l'argent : elle se teste avant de se généraliser.

## Méthode

- **Données** : *Hotel Booking Demand*, 119 390 réservations, arrivées de juillet 2015 à août 2017, deux hôtels au Portugal.
- **Nettoyage** : aucune ligne supprimée. Deux tarifs aberrants (−6,38 et 5 400) rendus manquants. Agence et entreprise absentes lues comme « aucune ».
- **Tests** : khi-deux et Mann-Whitney, jugés sur la taille de l'effet, avec et sans les lignes identiques.
- **Modèle** : LightGBM, 40 essais Optuna, validation glissante sur 2016, test sur 2017.
- **Variables écartées du modèle** : statut final, chambre attribuée, modifications, liste d'attente, parking et pays, car renseignés ou corrigés après la réservation.

## Limites

- Deux hôtels, 2015-2017 : les résultats ne se transposent pas tels quels à un autre établissement ni à aujourd'hui.
- Les associations observées ne sont pas des causes.
- Le fichier ne dit pas si une chambre annulée a été revendue, et ne précise pas la monnaie. L'euro est supposé.
- Les demandes spéciales ont pu être ajoutées après la réservation, ce qui peut flatter un peu le modèle.
