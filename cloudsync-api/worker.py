import json, logging, statistics
from app import client,table,queue
log=logging.getLogger();log.setLevel(logging.INFO)
def calculate(values): return {'count':len(values),'mean':statistics.mean(values),'min':min(values),'max':max(values)}
def handler(event,context):
    failures=[]; db=client('dynamodb')
    for record in event['Records']:
        try:
            key=json.loads(record['body'])['id']; item=db.get_item(TableName=table(),Key={'id':{'S':key}},ConsistentRead=True)['Item']
            if item['status']['S']=='DONE': continue
            result=calculate(json.loads(item['payload']['S'])['values'])
            db.update_item(TableName=table(),Key={'id':{'S':key}},UpdateExpression='SET #s=:s, #r=:r',ExpressionAttributeNames={'#s':'status','#r':'result'},ExpressionAttributeValues={':s':{'S':'DONE'},':r':{'S':json.dumps(result)}})
            log.info(json.dumps({'event':'job_completed','id':key}))
        except Exception:
            log.exception('job_failed'); failures.append({'itemIdentifier':record['messageId']})
            try: client('sqs').change_message_visibility(QueueUrl=queue(),ReceiptHandle=record['receiptHandle'],VisibilityTimeout=min(900,2**min(9,int(record.get('attributes',{}).get('ApproximateReceiveCount',1)))))
            except Exception: log.exception('retry_delay_failed')
    return {'batchItemFailures':failures}
