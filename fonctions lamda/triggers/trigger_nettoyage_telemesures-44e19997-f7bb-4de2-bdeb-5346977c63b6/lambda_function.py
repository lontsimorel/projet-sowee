import boto3, json, time

def lambda_handler(event, context):
    glue = boto3.client('glue')

    job_name = 'job_nettoyage_telemesures'
    crawler_name = 'donnees_nettoyees_crawler'

    # Lance le job Glue
    response = glue.start_job_run(JobName=job_name)
    job_run_id = response['JobRunId']
    print(f"Job Glue lancé : {job_run_id}")

    # Attente du job
    while True:
        status = glue.get_job_run(JobName=job_name, RunId=job_run_id)['JobRun']['JobRunState']
        print(f"État actuel du job : {status}")
        if status in ['SUCCEEDED', 'FAILED', 'STOPPED']:
            break
        time.sleep(30)

    # Si succès → lancer le crawler
    if status == 'SUCCEEDED':
        glue.start_crawler(Name=crawler_name)
        print(f"Crawler {crawler_name} lancé !")

    return {
        'statusCode': 200,
        'body': json.dumps(f"Pipeline exécuté avec statut {status}")
    }
