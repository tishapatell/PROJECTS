import time,logging
from app import client,queue
from worker import handler
while True:
    try:
        sqs=client('sqs'); url=queue()
        for m in sqs.receive_message(QueueUrl=url,WaitTimeSeconds=10,MaxNumberOfMessages=10,AttributeNames=['ApproximateReceiveCount']).get('Messages',[]):
            r=handler({'Records':[{'body':m['Body'],'messageId':m['MessageId'],'receiptHandle':m['ReceiptHandle'],'attributes':m.get('Attributes',{})}]},None)
            if not r['batchItemFailures']: sqs.delete_message(QueueUrl=url,ReceiptHandle=m['ReceiptHandle'])
    except Exception: logging.exception('poll failed');time.sleep(3)
