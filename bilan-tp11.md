# Bilan du TP11 · Détection de fraude

**Parcours B exécuté en local le 17 décembre 2026, après vérification des quotas à l’étape A1.**

## Données et modèles

Le générateur reproduit les 5 000 transactions du TP02, dont 568 fraudes.
La forêt apprend sur 3 750 observations et l’évaluation porte sur 1 250 observations.
Le registre MLflow local contient deux versions de `detection-fraude` à l’état `READY`.

| Modèle | Arbres | Profondeur | F1 | Précision | Rappel | P(fraude) pour Mme Benali |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bleu, v1 | 300 | 12 | 0,8636 | 0,8769 | 0,8507 | 0,8899 |
| Vert, v2 | 300 | 8 | 0,8594 | 0,9016 | 0,8209 | 0,8917 |

Le vert améliore la précision, mais détecte une proportion plus faible des fraudes réelles.
Le bleu conserve le meilleur F1 sur ce jeu de test.

## Validation des configurations

Le SDK a validé **8 ressources sur 8**. Deux défauts introduits dans une copie
ont été détectés, le champ inconnu `min_instance` dans `compute.yml` et
la valeur non entière `deux` dans `deploy-bleu.yml`. Le contrôle final passe
à nouveau pour les huit ressources.

## Déploiement et retour arrière

| Essai local | Appels | Bleu | Vert | Latence médiane côté client |
| --- | ---: | ---: | ---: | ---: |
| Bleu seul, probabilité 0,8899 | 20 | 20 | 0 | 51 ms |
| Trafic cible 90/10 | 200 | 176 | 24 | 50 ms |
| Vert forcé, probabilité 0,8917 | 1 | 0 | 1 | 56 ms |
| Retour au bleu, probabilité 0,8899 | 20 | 20 | 0 | 49 ms |

Les 200 appels mixtes ont tous renvoyé HTTP 200. Le vert a reçu 12 % du trafic,
ce qui est compatible avec un tirage aléatoire de probabilité 10 %.
La modification des poids a suffi pour revenir au bleu sans relancer les modèles.
Un essai supplémentaire avec un montant de –5 MAD a donné 0,0011 et HTTP 200.
Le service ne contrôle pas la positivité du montant.

## Quotas, coûts et arrêt

À l’étape A1, les fournisseurs Compute et Azure ML étaient initialement
`NotRegistered`. Après inscription, les régions autorisées prenant en charge
les espaces de travail étaient `spaincentral`, `norwayeast` et `switzerlandnorth`.
Dans chacune, Azure Compute affichait 0/4 cœurs DSv2 utilisés et 0/6 au total.
Azure ML indiquait 0/6 cœurs DSv2 dédiés. Ces limites ne s’additionnent pas.

Le sujet prévoit 16 cœurs pour les deux déploiements DS3_v2 simultanés,
ou 8 pour la variante DS2_v2. La bascule a donc été testée en local dès A1.
Aucune création de ressource Azure n’a été tentée et aucun message d’échec
de déploiement n’a été produit.

- Estimation du calcul par `couts.py` aux tarifs indicatifs du sujet : **1,36 USD**.
- Une instance DS3_v2 oubliée 730 heures représenterait **198,56 USD**.
- Coût Azure mesuré et suppression du groupe sans objet pour ce scénario local.
- Arrêt vérifié du registre, du routeur et des deux déploiements. Ports 5000, 5010, 5011 et 5012 libres.

## Captures du parcours B

La deuxième capture montre le registre MLflow. Les quatre autres montrent
les sorties conservées dans le lecteur local de journaux de la séance.

1. [Validation des huit configurations et détection des deux fautes](captures/capture-1.jpg)
2. [Modèle detection-fraude et versions 1 et 2](captures/capture-2.jpg)
3. [Appel initial et extrait du journal du routeur](captures/capture-3.jpg)
4. [Trafic 90/10, vert forcé puis retour au bleu](captures/capture-4.jpg)
5. [Simulation des coûts et arrêt vérifié des services](captures/capture-5.jpg)
