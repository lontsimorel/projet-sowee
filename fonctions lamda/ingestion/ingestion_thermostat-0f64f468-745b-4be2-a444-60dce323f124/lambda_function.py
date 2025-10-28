import boto3, csv, random, io

def lambda_handler(event, context):

    s3 = boto3.client('s3')
    bucket = 'sowee-donnees-brute'
    key = 'relationnel/appareils/thermostat_brut.csv'

    modeles = ["T100", "T200", "T300", "SoweeMini"]
    firmwares = ["v1.0", "v1.1", "v2.0", "v3.2"]
    statuts = ["Actif", "Inactif", "Maintenance"]

    csv_buffer = io.StringIO()
    writer = csv.writer(csv_buffer)
    writer.writerow(["id_appareil","id_foyer","modele","firmware","date_installation","statut"])

    for i in range(1,501):
        id_foyer = f"F{random.randint(1,500):05d}"
        ligne = [
            f"A{i:05d}", id_foyer, random.choice(modeles), random.choice(firmwares),
            f"202{random.randint(0,4)}-{random.randint(1,12):02d}-{random.randint(1,28):02d}",
            random.choice(statuts)
        ]

        # 5 % d’erreurs aléatoires
        if random.random() < 0.05:
            erreur = random.choice(["date_fausse", "firmware_vide", "modele_invalide"])
            if erreur == "date_fausse":
                ligne[4] = "2035-12-31"  # date future 
            elif erreur == "firmware_vide":
                ligne[3] = ""
            elif erreur == "modele_invalide":
                ligne[2] = "???"

        writer.writerow(ligne)

    s3.put_object(Bucket=bucket, Key=key, Body=csv_buffer.getvalue().encode("utf-8"))
    return f" {key} généré et envoyé dans {bucket}"
