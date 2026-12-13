import os, json, hashlib, uuid, time, logging
import boto3
from botocore.exceptions import ClientError
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from mangum import Mangum
app=FastAPI(title="CloudSync API")
logging.basicConfig(level=logging.INFO)
def client(service):
    return boto3.client(service, endpoint_url=os.getenv("AWS_ENDPOINT_URL"), region_name=os.getenv("AWS_REGION","us-east-1"))
def table(): return os.getenv("TABLE_NAME","cloudsync-jobs")
def queue(): return os.getenv("QUEUE_URL") or client("sqs").get_queue_url(QueueName="cloudsync-jobs")["QueueUrl"]
class Job(BaseModel):
    values: list[float] = Field(min_length=1,max_length=10000)
@app.get('/health')
def health(): return {"status":"ok"}
@app.post('/jobs',status_code=202)
def submit(job:Job, idempotency_key:str=Header(min_length=1,max_length=128)):
    db=client('dynamodb'); key=hashlib.sha256(idempotency_key.encode()).hexdigest(); payload=job.model_dump_json(); digest=hashlib.sha256(payload.encode()).hexdigest()
    try:
        db.put_item(TableName=table(),Item={'id':{'S':key},'digest':{'S':digest},'status':{'S':'PENDING'},'payload':{'S':payload}},ConditionExpression='attribute_not_exists(id)')
    except ClientError as e:
        if e.response['Error']['Code']!='ConditionalCheckFailedException': raise
        item=db.get_item(TableName=table(),Key={'id':{'S':key}},ConsistentRead=True)['Item']
        if item['digest']['S']!=digest: raise HTTPException(409,'Key already used for different payload')
        if item['status']['S']!='PENDING': return {'id':key,'status':item['status']['S']}
    client('sqs').send_message(QueueUrl=queue(),MessageBody=json.dumps({'id':key}))
    return {'id':key,'status':'PENDING'}
@app.get('/jobs/{key}')
def status(key:str):
    item=client('dynamodb').get_item(TableName=table(),Key={'id':{'S':key}},ConsistentRead=True).get('Item')
    if not item: raise HTTPException(404,'Unknown job')
    return {k:next(iter(v.values())) for k,v in item.items() if k not in ('payload','digest')}
handler=Mangum(app)
