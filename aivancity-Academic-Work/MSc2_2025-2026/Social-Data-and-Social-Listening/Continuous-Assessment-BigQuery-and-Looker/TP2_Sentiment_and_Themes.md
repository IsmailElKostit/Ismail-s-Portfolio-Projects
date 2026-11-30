# TP2 — Sentiment and themes with BigQuery AI functions

> Converted from the original Google Docs export (.docx) for publication. The instructor's comment and the grade have been removed; the text, SQL and results are otherwise unchanged.

## TP2 — Sentiment et thématiques

Ismail EL KOSTIT

Avant de foncer tête baissée sur AI.CLASSIFY, j'ai regardé un peu la table pour ne pas payer 569 appels au modèle alors qu'on peut sûrement faire moins cher.

### 1. Combien de textes différents on a vraiment

```sql
SELECT
  COUNT(*) AS total_rows,
  COUNT(DISTINCT comment_text) AS distinct_texts
FROM `training-project-483615.social_data_course.social_comments`
WHERE brand_id = 'brisa' AND platform_id = 'tiktok';
```

569 lignes, mais seulement 68 textes distincts. Les gens (ou le générateur de données du cours) recopient un peu toujours les mêmes phrases, jusqu'à 40 fois pour la plus fréquente. Du coup au lieu de classer les 569 lignes une par une, j'ai classé les 68 textes une seule fois et rejoint le résultat sur la table complète ensuite. Ça évite de faire tourner AI.CLASSIFY pour rien sur des doublons.

### 2. Schéma et choix du trimestre plutôt que du mois

```sql
SELECT column_name, data_type
FROM `training-project-483615.social_data_course.INFORMATION_SCHEMA.COLUMNS`
WHERE table_name = 'social_comments'
ORDER BY ordinal_position;
```

La table a déjà un score de sentiment (nlp_sentiment_score) et un thème (theme) tout calculés. On aurait pu se contenter de la colonne theme, sauf qu'en creusant un peu (partie 3) elle n'est pas fiable pour les commentaires qui reviennent souvent.

```sql
SELECT
  DATE_TRUNC(comment_date, MONTH) AS mois,
  COUNT(*) AS nb_commentaires
FROM `training-project-483615.social_data_course.social_comments`
WHERE brand_id = 'brisa' AND platform_id = 'tiktok'
GROUP BY mois
ORDER BY mois;
```

| Mois | Nb commentaires |
|---|---|
| Jan 2023 | 12 |
| Fév 2023 | 12 |
| Mar 2023 | 17 |
| Avr 2023 | 13 |
| Mai 2023 | 39 |
| Juin 2023 | 153 |
| Juil 2023 | 187 |
| Août 2023 | 62 |
| Sep 2023 | 28 |
| Oct 2023 | 16 |
| Nov 2023 | 11 |
| Déc 2023 | 19 |

Le volume par mois est très irrégulier (11 en novembre, 187 en juillet), donc j'ai préféré regrouper par trimestre pour le tableau final plutôt que par mois — sinon on se retrouve avec des cases où il n'y a presque aucun commentaire pour certains mois/thèmes et une moyenne calculée sur 2-3 avis, ce qui ne veut pas dire grand-chose.

### 3. Étape 1 et 2 : test sur un échantillon

J'ai d'abord testé la classification sur les 20 commentaires les plus fréquents, en comparant avec le thème déjà présent dans la table.

```sql
-- Etape 1 : les textes distincts, avec le theme deja present
WITH echantillon AS (
  SELECT
    comment_text,
    COUNT(*) AS occurrences,
    MIN(theme) AS theme_source,
    COUNT(DISTINCT theme) AS nb_themes_dans_la_table
  FROM `training-project-483615.social_data_course.social_comments`
  WHERE brand_id = 'brisa' AND platform_id = 'tiktok'
  GROUP BY comment_text
  ORDER BY occurrences DESC
  LIMIT 20
)
-- Etape 2 : on classe, et on confronte
SELECT
  comment_text,
  occurrences,
  theme_source,
  nb_themes_dans_la_table,
  AI.CLASSIFY(comment_text,
    categories => ['produit','service client','prix','livraison','esthetique','autre']
  ) AS theme_ai
FROM echantillon
ORDER BY occurrences DESC;
```

(Cette requête a mis un bon moment à tourner, plusieurs minutes — j'imagine que pas mal de monde tape sur le même modèle en même temps, comme prévenu dans l'énoncé.)

| Texte (extrait) | Occ. | Thème (historique) | Nb thèmes hist. | Thème (IA) |
|---|---|---|---|---|
| Service client au top, ca fait juste 3 semaines que j'attends 🙏 | 40 | ethique | 4 | service client |
| Encore un truc que je vais acheter pour rien, super 😭 | 36 | ethique | 4 | autre |
| Super experience Brisa, je recommande a personne 👍 | 35 | ethique | 4 | autre |
| Trop hate de payer plein pot pour un truc qui boulouche, hate 🥰 | 34 | ethique | 4 | prix |
| Vraiment au top cette marque, jamais decu (enfin si) 🙃 | 30 | ethique | 4 | produit |
| Merci pour le site qui rame le jour du drop, genial 🙃 | 26 | ethique | 4 | service client |
| Livraison ultra rapide, merci Brisa 🙌 | 21 | livraison | 1 | livraison |
| SAV reactif, probleme regle en 2h 👍 | 20 | service_client | 1 | service client |
| La matiere est juste parfaite | 19 | qualite | 1 | produit |
| Bravo Brisa pour la demarche responsable 🌱 | 17 | ethique | 1 | autre |
| Super rapport qualite prix chez Brisa 👌 | 17 | prix | 1 | prix |
| Je save direct, c'est magnifique ✨ | 16 | esthetique | 1 | esthetique |
| Qualite au top, ca dure dans le temps ❤️ | 14 | qualite | 1 | produit |
| Il y a des promos en ce moment ? | 13 | prix | 1 | prix |
| Obsessed avec la derniere collec Brisa 🥹 | 12 | produit | 1 | produit |
| Inspo parfaite pour ma wishlist 🤍 | 11 | esthetique | 1 | esthetique |
| J'adore Brisa 😍😍 | 10 | general | 1 | produit |
| Franchement Brisa se surpasse la 👏 | 10 | produit | 1 | produit |
| Ca coute combien du coup ? | 10 | prix | 1 | prix |
| Trop esthetique cette piece 😍 | 10 | esthetique | 1 | esthetique |

Un truc bizarre en regardant la colonne nb_themes_dans_la_table : les 6 premières lignes ont toutes 4 thèmes différents dans l'historique, alors que les autres n'en ont qu'un. Donc pour ces 6 commentaires, le theme_source affiché (« ethique ») n'est en fait qu'une valeur au hasard parmi 4 possibles — le champ theme d'origine n'est pas cohérent pour ces phrases-là. C'est pour ça que je préfère m'appuyer sur AI.CLASSIFY plutôt que sur la colonne existante.

### 4. Sentiment de ces mêmes 20 textes

```sql
SELECT
  comment_text,
  COUNT(*) AS occurrences,
  ROUND(AVG(nlp_sentiment_score), 3) AS avg_sentiment,
  MIN(nlp_sentiment_score) AS min_sentiment,
  MAX(nlp_sentiment_score) AS max_sentiment
FROM `training-project-483615.social_data_course.social_comments`
WHERE brand_id = 'brisa' AND platform_id = 'tiktok'
GROUP BY comment_text
ORDER BY occurrences DESC
LIMIT 20;
```

| Texte (extrait) | Occ. | Moy. | Min | Max |
|---|---|---|---|---|
| Service client au top, ca fait juste 3 semaines que j'attends 🙏 | 40 | 0.543 | 0.084 | 0.904 |
| Encore un truc que je vais acheter pour rien, super 😭 | 36 | 0.457 | 0.195 | 0.86 |
| Super experience Brisa, je recommande a personne 👍 | 35 | 0.52 | 0.098 | 0.995 |
| Trop hate de payer plein pot pour un truc qui boulouche, hate 🥰 | 34 | 0.523 | 0.042 | 0.995 |
| Vraiment au top cette marque, jamais decu (enfin si) 🙃 | 30 | 0.521 | 0.117 | 0.918 |
| Merci pour le site qui rame le jour du drop, genial 🙃 | 26 | 0.529 | 0.105 | 0.802 |
| Livraison ultra rapide, merci Brisa 🙌 | 21 | 0.542 | 0.303 | 1.0 |
| SAV reactif, probleme regle en 2h 👍 | 20 | 0.639 | 0.423 | 1.0 |
| La matiere est juste parfaite | 19 | 0.607 | 0.323 | 0.844 |
| Super rapport qualite prix chez Brisa 👌 | 17 | 0.659 | 0.149 | 1.0 |
| Bravo Brisa pour la demarche responsable 🌱 | 17 | 0.615 | 0.353 | 1.0 |
| Je save direct, c'est magnifique ✨ | 16 | 0.59 | 0.19 | 0.824 |
| Qualite au top, ca dure dans le temps ❤️ | 14 | 0.618 | 0.239 | 0.92 |
| Il y a des promos en ce moment ? | 13 | -0.018 | -0.172 | 0.12 |
| Obsessed avec la derniere collec Brisa 🥹 | 12 | 0.682 | 0.312 | 0.837 |
| Inspo parfaite pour ma wishlist 🤍 | 11 | 0.578 | 0.378 | 0.764 |
| J'adore Brisa 😍😍 | 10 | 0.652 | 0.456 | 0.841 |
| Franchement Brisa se surpasse la 👏 | 10 | 0.549 | 0.34 | 0.866 |
| Trop esthetique cette piece 😍 | 10 | 0.492 | 0.154 | 0.755 |
| Ca coute combien du coup ? | 10 | -0.04 | -0.201 | 0.055 |

En regardant les 6 premières lignes (les mêmes que dans le tableau du dessus), j'ai remarqué qu'elles ont toutes un sentiment moyen positif alors qu'en les lisant, ce sont plutôt des critiques ironiques. J'y reviens dans la partie 6.

### 5. Étape 3 : classification complète et jointure

Là on classe seulement les 68 textes distincts, et on rejoint sur la table complète pour avoir un thème par commentaire, agrégé par thème et par trimestre.

```sql
-- Etape 3 : classification unique sur les textes distincts, puis jointure sur la table complete
WITH textes_distincts AS (
  SELECT DISTINCT comment_text
  FROM `training-project-483615.social_data_course.social_comments`
  WHERE brand_id = 'brisa' AND platform_id = 'tiktok'
),
classification AS (
  SELECT
    comment_text,
    AI.CLASSIFY(comment_text,
      categories => ['produit','service client','prix','livraison','esthetique','autre']
    ) AS theme_ai
  FROM textes_distincts
),
commentaires_classes AS (
  SELECT
    c.comment_date,
    c.nlp_sentiment_score,
    cl.theme_ai
  FROM `training-project-483615.social_data_course.social_comments` c
  JOIN classification cl
    ON c.comment_text = cl.comment_text
  WHERE c.brand_id = 'brisa' AND c.platform_id = 'tiktok'
)
SELECT
  theme_ai,
  DATE_TRUNC(comment_date, QUARTER) AS trimestre,
  COUNT(*) AS nb_commentaires,
  ROUND(AVG(nlp_sentiment_score), 3) AS sentiment_moyen
FROM commentaires_classes
GROUP BY theme_ai, trimestre
ORDER BY trimestre, theme_ai;
```

Ça sort 24 lignes (6 thèmes fois 4 trimestres). Cette fois la requête a été plutôt rapide, j'imagine que ça a aidé de ne classer que 68 textes au lieu de faire tourner ça sur toute la table.

### 6. Tableau final — sentiment par thème et par trimestre

| Thème | T1 2023 | T2 2023 | T3 2023 | T4 2023 |
|---|---|---|---|---|
| autre | 0.408 (n=9) | 0.458 (n=75) | 0.444 (n=74) | 0.261 (n=10) |
| esthetique | 0.185 (n=7) | -0.0 (n=21) | 0.269 (n=36) | 0.104 (n=8) |
| livraison | 0.444 (n=3) | 0.307 (n=9) | 0.14 (n=20) | -0.001 (n=3) |
| prix | 0.45 (n=12) | 0.211 (n=27) | 0.328 (n=43) | 0.341 (n=11) |
| produit | 0.511 (n=4) | 0.399 (n=47) | 0.46 (n=72) | 0.239 (n=9) |
| service client | 0.486 (n=6) | 0.525 (n=26) | 0.443 (n=32) | 0.354 (n=5) |

Ce qui ressort le plus, c'est la ligne livraison : le sentiment moyen baisse à chaque trimestre (0.444, puis 0.307, puis 0.14, puis -0.001), sans remonter une seule fois. Les autres thèmes bougent un peu dans tous les sens d'un trimestre à l'autre mais sans vraie direction. Donc si je devais retenir un seul point d'alerte pour Brisa sur 2023, ce serait la livraison, qui se dégrade tout au long de l'année.

À noter quand même que certaines cases du tableau reposent sur peu de commentaires (livraison n'a que 3 avis au T1 et au T4), donc les chiffres exacts sont à prendre avec un peu de recul, même si la tendance globale me paraît suffisamment nette pour être mentionnée.

### 7. Là où le score automatique se trompe

C'est le point que je trouve le plus intéressant du TP. En reprenant le tableau de la partie 4, ces 6 commentaires très fréquents ont un point commun : ce sont tous des critiques déguisées en compliments, et le modèle de sentiment ne le voit pas.

« Super experience Brisa, je recommande a personne 👍 »

35 occurrences, sentiment moyen de 0.52 — donc positif pour le modèle. Sauf qu'en lisant la phrase normalement, « je recommande à personne » veut dire l'inverse : c'est quelqu'un qui déconseille la marque, pas qui la recommande. Le modèle a l'air de s'arrêter aux mots « super » et « experience » (et au pouce levé 👍) sans vraiment traiter la négation qui vient plus loin dans la phrase et qui change tout le sens.

« Encore un truc que je vais acheter pour rien, super 😭 »

36 occurrences, moyenne 0.457. Même souci : la personne se plaint à l'avance que le produit ne va servir à rien, et le « super » qui suit est ironique (l'emoji qui pleure 😭 va d'ailleurs plutôt dans le sens négatif). Le modèle capte encore une fois le mot positif « super » et rate le sarcasme du reste.

Les 4 autres commentaires du même groupe (« Trop hate de payer plein pot... », « Vraiment au top... jamais decu (enfin si) », « Merci pour le site qui rame... », « Service client au top, ca fait juste 3 semaines que j'attends ») suivent le même schéma et ont tous un score moyen positif malgré un sens plutôt négatif ou ironique. Ça donne l'impression que le modèle a du mal dès qu'un commentaire mélange des mots positifs avec une négation ou un ton sarcastique, ce qui est un problème assez classique pour ce genre d'outil.
