import boto3
import csv
import random
import io
import json


def lambda_handler(event, context):
 
    s3 = boto3.client('s3')
    bucket_name = 'sowee-donnees-brute'
    key = 'relationnel/foyers/foyers_brut.csv'

    # Villes et logements diversifiés
    villes = [
        ("Paris","75000"),("Lyon","69000"),("Bordeaux","33000"),("Toulouse","31000"),
        ("Lille","59000"),("Nice","06000"),("Nantes","44000"),("Strasbourg","67000"),
        ("Rennes","35000"),("Grenoble","38000")
    ]
    logements = ["Appartement", "Maison", "Studio"]
    chauffages = ["Électrique", "Gaz", "Pompe à chaleur", "Bois"]

    csv_buffer = io.StringIO()
    writer = csv.writer(csv_buffer)
    writer.writerow(["id_foyer","code_postal","ville","type_logement","surface_m2","nb_occupants","type_chauffage"])

    for i in range(1, 501):
        ville, cp = random.choice(villes)
        foyer = [
            f"F{i:05d}", cp, ville, random.choice(logements),
            random.randint(20,200), random.randint(1,6), random.choice(chauffages)
        ]

        # 5 % de chance d'introduire une erreur
        if random.random() < 0.05:
            erreur = random.choice(["ville_vide", "surface_texte", "code_postal_invalide"])
            if erreur == "ville_vide":
                foyer[2] = ""  # ville manquante
            elif erreur == "surface_texte":
                foyer[4] = "grand"  # texte au lieu de nombre
            elif erreur == "code_postal_invalide":
                foyer[1] = random.choice(["ABCDE", "99999", "00000"])

        writer.writerow(foyer)

    # Envoi dans S3
    s3.put_object(Bucket=bucket_name, Key=key, Body=csv_buffer.getvalue().encode("utf-8"))

    return {
        'statusCode': 200,
        'body': json.dumps('injestion  terminée')
    }
