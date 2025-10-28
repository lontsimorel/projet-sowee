import boto3, csv, random, io, datetime

def lambda_handler(event, context):
    """
    Génère 500 enregistrements de facturation (5% avec erreurs).
    Envoie le fichier dans s3://sowee-donnees-brute/relationnel/facturation/facturation_brut.csv
    """

    s3 = boto3.client('s3')
    bucket = 'sowee-donnees-brute'
    key = 'relationnel/facturation/facturation_brut.csv'

    csv_buffer = io.StringIO()
    writer = csv.writer(csv_buffer)
    writer.writerow(["id_foyer","date_facture","kwh","tarif_eur_kwh","cout_eur"])

    for i in range(1,501):
        id_foyer = f"F{random.randint(1,500):05d}"
        date_facture = datetime.date(2024, random.randint(1,12), random.randint(1,28))
        kwh = round(random.uniform(50,800),2)
        tarif = round(random.uniform(0.12,0.22),3)
        cout = round(kwh*tarif,2)

        ligne = [id_foyer, str(date_facture), kwh, tarif, cout]

        # 5% erreurs simulées
        if random.random() < 0.05:
            erreur = random.choice(["kwh_negatif", "tarif_texte", "cout_vide"])
            if erreur == "kwh_negatif":
                ligne[2] = -abs(kwh)
            elif erreur == "tarif_texte":
                ligne[3] = "deux"
            elif erreur == "cout_vide":
                ligne[4] = ""

        writer.writerow(ligne)

    s3.put_object(Bucket=bucket, Key=key, Body=csv_buffer.getvalue().encode("utf-8"))
    return f"{key} généré et envoyé dans {bucket}"
