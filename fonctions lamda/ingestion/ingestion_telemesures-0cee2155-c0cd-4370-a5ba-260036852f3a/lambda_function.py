import boto3, json, random, datetime, io

def lambda_handler(event, context):
 
    s3 = boto3.client('s3')
    bucket = 'sowee-donnees-brute'
    key = 'non_relationnel/telemesures/telemesures.json'

    mesures = []
    for i in range(1,1001):
        data = {
            "id_appareil": f"A{random.randint(1,500):05d}",
            "horodatage": (datetime.datetime.now() - datetime.timedelta(minutes=random.randint(0,10000))).isoformat(),
            "temperature_int": round(random.uniform(17,23),2),
            "temperature_ext": round(random.uniform(-2,35),2),
            "consigne": random.choice([19,20,21,22]),
            "puissance_w": random.randint(200,2000),
            "humidite": round(random.uniform(30,80),1),
            "mode": random.choice(["Auto","Confort","Eco"])
        }

        # 5 % d'erreurs
        if random.random() < 0.05:
            erreur = random.choice(["valeur_vide","temperature_str","puissance_negative"])
            if erreur == "valeur_vide":
                data["humidite"] = None
            elif erreur == "temperature_str":
                data["temperature_int"] = "chaud"
            elif erreur == "puissance_negative":
                data["puissance_w"] = -500

        mesures.append(data)

    s3.put_object(Bucket=bucket, Key=key, Body=json.dumps(mesures, indent=2).encode("utf-8"))
    return f"{key} généré et envoyé dans {bucket}"
