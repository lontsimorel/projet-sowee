import boto3
import json
import time

def lambda_handler(event, context):
    glue = boto3.client('glue')

    job_name = 'job_insertion_telemesures_DynamoDB'

    # Log du fichier détecté
    for record in event['Records']:
        file_path = record['s3']['object']['key']
        print(f"Nouveau fichier détecté : s3://{record['s3']['bucket']['name']}/{file_path}")

    # Lancement du job Glue
    response = glue.start_job_run(JobName=job_name)
    job_run_id = response['JobRunId']
    print(f"Job Glue lancé : {job_run_id}")

    # Attente de fin du job
    while True:
        status = glue.get_job_run(JobName=job_name, RunId=job_run_id)['JobRun']['JobRunState']
        print(f"État actuel du job : {status}")
        if status in ['SUCCEEDED', 'FAILED', 'STOPPED']:
            break
        time.sleep(15)

    print(f"Job terminé avec statut {status}")

    return {
        'statusCode': 200,
        'body': json.dumps(f"Pipeline télémesures exécuté avec statut {status}")
    }
