DOCUMENTATION TECHNIQUE DU PROJET SOWEE

Données thermostats connectés



Auteur: Morel

Date : Octobre 2025

Entreprise : Projet de démonstration AWS Data Engineering



# **1. Contexte général**



L’objectif du projet Sowee est de concevoir une chaîne de traitement de données entièrement automatisée permettant de collecter, nettoyer, stocker et analyser les données issues de thermostats connectés.



Les données concernent plusieurs volets :



Les foyers clients et leurs caractéristiques.



Les thermostats installés dans ces foyers.



Les facturations énergétiques associées.



Les télémesures collectées en continu (température, humidité, puissance, etc.).



Les événements techniques signalés par les appareils (erreurs, alertes, redémarrages, etc.).



Le projet a été intégralement conçu sur AWS, en s’appuyant sur les services suivants :



Amazon S3 pour le stockage des données brutes, nettoyées et analysées.



AWS Glue pour le nettoyage, la transformation et le catalogage.



AWS Lambda pour l’orchestration et l’automatisation des traitements.



Amazon Athena pour les analyses SQL et la création d’indicateurs.



Amazon DynamoDB pour l’exploitation des données semi-structurées (JSON).



IAM (Identity and Access Management) pour la gestion fine des rôles et politiques d’accès.



# 2\. Architecture globale du projet



L’architecture repose sur trois zones principales dans S3 :



a. Zone brute



Chemin : s3://sowee-donnees-brute/



Elle contient les données sources générées par des fonctions Lambda simulant des arrivées de fichiers :



relationnel/foyers/foyers\_brut.csv



relationnel/appareils/thermostat\_brut.csv



relationnel/facturation/facturation\_brut.csv



non\_relationnel/telemesures/telemesures.json



non\_relationnel/evenements/evenements.json



Ces fichiers contiennent volontairement des erreurs et des incohérences (valeurs manquantes, formats incorrects, dates futures, chaînes invalides, etc.).



b. Zone nettoyée



Chemin : s3://sowee-donnees-nettoyes/



Elle contient les données corrigées par les jobs Glue :



relationnel/foyers\_clean/foyers\_clean.csv



relationnel/thermostat\_clean/thermostat\_clean.csv



relationnel/facturation\_clean/facturation\_clean.csv



non\_relationnel/telemesures\_clean/telemesures\_clean.json



non\_relationnel/evenements\_clean/evenements\_clean.json



Chaque fichier est nettoyé par un job Glue Python. Les règles appliquées concernent :



La normalisation des chaînes de caractères.



La validation des formats (code postal, firmware, horodatage).



La suppression des doublons.



Le filtrage des valeurs aberrantes.



Le respect de contraintes numériques (bornes min/max, valeurs positives, etc.).



Les fichiers sont réécrits proprement dans la zone nettoyée avec un encodage UTF-8.



c. Zone d’analyse



Chemin : s3://sowee-donnees-analyses/



Cette zone contient les exports et agrégations produits par Athena :



Fichiers d’indicateurs en Parquet (KPI énergétiques par foyer).



Résultats d’analyses SQL stockés à des fins de reporting.



# 3\. Automatisation avec AWS Lambda et Glue Triggers



L’automatisation du projet repose sur plusieurs fonctions Lambda et triggers Glue.



a. Génération automatique des données brutes



Chaque dataset brut (foyers, thermostats, facturation, télémetries, événements) est généré par une fonction Lambda spécifique.

Ces fonctions créent un fichier CSV ou JSON aléatoire dans la zone brute, simulant l’arrivée de nouvelles données chaque jour.



b. Nettoyage automatique à l’arrivée d’un fichier brut



Une seconde série de fonctions Lambda détecte la présence d’un nouveau fichier dans la zone brute (grâce à un déclencheur S3 Event Notification).

Chaque fonction appelle le job Glue correspondant :



job\_nettoyage\_foyers



job\_nettoyage\_thermostats



job\_nettoyage\_facturation



job\_nettoyage\_telemesures



job\_nettoyage\_evenements



Lorsque le job réussit, la fonction Lambda exécute automatiquement le crawler Glue associé afin de mettre à jour le Data Catalog.



Exemple de Lambda de nettoyage :



def lambda\_handler(event, context):

&nbsp;   glue = boto3.client('glue')

&nbsp;   job\_name = 'job\_nettoyage\_foyers'

&nbsp;   crawler\_name = 'donnees\_nettoyees\_crawler'



&nbsp;   response = glue.start\_job\_run(JobName=job\_name)

&nbsp;   job\_run\_id = response\['JobRunId']



&nbsp;   # Attente du succès du job

&nbsp;   while True:

&nbsp;       status = glue.get\_job\_run(JobName=job\_name, RunId=job\_run\_id)\['JobRun']\['JobRunState']

&nbsp;       if status in \['SUCCEEDED', 'FAILED', 'STOPPED']:

&nbsp;           break

&nbsp;       time.sleep(30)



&nbsp;   if status == 'SUCCEEDED':

&nbsp;       glue.start\_crawler(Name=crawler\_name)





Chaque fonction Lambda dispose d’un rôle IAM spécifique autorisant uniquement les actions nécessaires :



glue:StartJobRun



glue:GetJobRun



glue:StartCrawler



s3:GetObject



logs:PutLogEvents



# 4\. Catalogue de données Glue et requêtes Athena



Le Glue Data Catalog centralise les métadonnées.

Chaque dataset nettoyé est représenté sous forme de table externe dans la base :

database: sowee\_bdd\_nettoyees.



Exemples de tables :



foyers\_clean



thermostat\_clean



facturation\_clean



telemesures\_clean



evenements\_clean



Une fois cataloguées, ces tables sont interrogeables depuis Amazon Athena avec des requêtes SQL standards.



Exemples de requêtes exécutées :



-- Consommation moyenne par type de logement

SELECT f.type\_logement,

&nbsp;      ROUND(AVG(fa.kwh), 2) AS conso\_moyenne\_kwh

FROM sowee\_bdd\_nettoyees.foyers\_clean f

JOIN sowee\_bdd\_nettoyees.facturation\_clean fa

&nbsp; ON f.id\_foyer = fa.id\_foyer

GROUP BY f.type\_logement

ORDER BY conso\_moyenne\_kwh DESC;



-- Nombre de thermostats actifs par type de logement

SELECT f.type\_logement, COUNT(t.id\_appareil) AS nb\_thermostats\_actifs

FROM sowee\_bdd\_nettoyees.foyers\_clean f

JOIN sowee\_bdd\_nettoyees.thermostat\_clean t

&nbsp; ON f.id\_foyer = t.id\_foyer

WHERE t.statut = 'Actif'

GROUP BY f.type\_logement

ORDER BY nb\_thermostats\_actifs DESC;





Les résultats permettent de visualiser les comportements énergétiques par type d’habitat, par technologie de chauffage ou encore selon les zones géographiques.



# 5\. Stockage et analyse NoSQL avec DynamoDB



Les fichiers JSON nettoyés (télémesures et événements) sont insérés dans DynamoDB pour des analyses plus dynamiques.



Deux tables ont été créées :



telemesures\_table (clé : id\_appareil + horodatage)



evenements\_table (clé : id\_appareil + horodatage)



Les jobs Glue d’insertion s’occupent de :



Lire le fichier JSON depuis S3.



Convertir les valeurs flottantes en Decimal (pour compatibilité DynamoDB).



Supprimer les NaN et Infinity.



Charger les données par lot avec batch\_writer().



Ces tables sont ensuite interrogeables depuis Python ou via des notebooks Glue pour mesurer les tendances (moyennes de température, taux d’humidité, répartition des événements, etc.).

# 

# 6\. Sécurité et IAM



Chaque ressource AWS utilise un rôle IAM restreint :



Les rôles Lambda n’ont accès qu’à leur compartiment S3 et aux actions Glue nécessaires.



Les rôles Glue disposent de permissions S3 et DynamoDB limitées.



Les politiques iam:PassRole ont été explicitement accordées pour les notebooks Glue.



Cette granularité garantit la sécurité des accès et la traçabilité complète des traitements.



# 7\. Résultats et analyses principales



Les indicateurs calculés à partir d’Athena ont permis d’obtenir :



La consommation moyenne par type de logement et type de chauffage.



Le tarif moyen par année de facturation.



Le nombre de thermostats actifs par catégorie de logement.



Les températures moyennes par mode de fonctionnement (Auto, Confort, Éco).



La corrélation entre puissance consommée et température extérieure.



Les jeux de données ont ensuite été exportés vers S3 au format Parquet compressé, facilitant les analyses futures ou l’alimentation d’un dashboard BI.



# 8\. Dictionnaire de données



Un dictionnaire complet des tables (relationnelles et non relationnelles) a été produit au format Excel.

Chaque feuille décrit les colonnes, types, contraintes, exemples et descriptions métier.



Ce document sert de référence technique et fonctionnelle pour toute personne souhaitant exploiter les données Sowee.



# 9\. Conclusion



Le projet Sowee démontre la mise en œuvre complète d’un pipeline de données industrialisé sur AWS, depuis la génération jusqu’à l’analyse.



Cette solution est :



Entièrement automatisée (via Lambda et Glue Triggers).



Scalable (capable de traiter plusieurs milliers d’enregistrements sans intervention humaine).



Sécurisée (grâce à IAM et aux permissions minimales).



Polyvalente, car elle combine des données relationnelles et non relationnelles.



Ce projet illustre la capacité à construire une architecture cloud moderne pour la data ingestion, la data quality et l’analyse avancée à partir d’un cas d’usage concret.

