import boto3, json, random, datetime

def lambda_handler(event, context):
    """
    Génère 500 événements (erreurs, alertes...) en JSON.
    Envoie dans s3://sowee-donnees-brute/non_relationnel/evenements/evenements.json
    """

    s3 = boto3.client('s3')
    bucket = 'sowee-donnees-brute'
    key = 'non_relationnel/evenements/evenements.json'

    niveaux = ["Info","Warning","Erreur"]
    types = ["Perte de connexion","Batterie faible","Température anormale","Redémarrage"]

    evenements = []
    for i in range(1,501):
        evt = {
            "id_appareil": f"A{random.randint(1,500):05d}",
            "horodatage": (datetime.datetime.now() - datetime.timedelta(hours=random.randint(0,500))).isoformat(),
            "type_evenement": random.choice(types),
            "message": "Événement signalé par l’appareil.",
            "niveau": random.choice(niveaux)
        }

        # 5 % d’erreurs simulées
        if random.random() < 0.05:
            erreur = random.choice(["niveau_invalide","horodatage_vide"])
            if erreur == "niveau_invalide":
                evt["niveau"] = "Critique+++"
            elif erreur == "horodatage_vide":
                evt["horodatage"] = ""

        evenements.append(evt)

    s3.put_object(Bucket=bucket, Key=key, Body=json.dumps(evenements, indent=2).encode("utf-8"))
    return f" {key} généré et envoyé dans {bucket}"
