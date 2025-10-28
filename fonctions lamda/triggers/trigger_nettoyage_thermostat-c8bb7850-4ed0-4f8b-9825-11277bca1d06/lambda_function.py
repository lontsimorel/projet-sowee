import boto3
import json
import time

def lambda_handler(event, context):
    glue = boto3.client('glue')

    # Paramètres
    job_name = 'job_nettoyage_thermostats'
    crawler_name = 'donnees_nettoyees_crawler'

    # Lancer le job Glue
    response = glue.start_job_run(JobName=job_name)
    job_run_id = response['JobRunId']
    print(f"Job Glue lancé : {job_run_id}")

    # Attendre la fin du job
    while True:
        status = glue.get_job_run(JobName=job_name, RunId=job_run_id)['JobRun']['JobRunState']
        print(f"État actuel du job : {status}")
        if status in ['SUCCEEDED', 'FAILED', 'STOPPED']:
            break
        time.sleep(30)

    # Si job réussi → lancer le crawler
    if status == 'SUCCEEDED':
        print("Job terminé avec succès. Lancement du crawler…")
        glue.start_crawler(Name=crawler_name)
        print(f"Crawler {crawler_name} lancé !")
    else:
        print("Job échoué, pas de lancement du crawler.")

    return {
        'statusCode': 200,
        'body': json.dumps(f"Pipeline thermostat exécuté avec statut {status}")
    }
