import os,boto3
from app import metrics
if __name__=='__main__':
    cw=boto3.client('cloudwatch',region_name=os.getenv('AWS_REGION','us-east-1'),endpoint_url=os.getenv('AWS_ENDPOINT_URL'))
    for row in metrics():
        cw.put_metric_data(Namespace='ServiceWatch',MetricData=[{'MetricName':name,'Value':float(row[key]),'Dimensions':[{'Name':'Service','Value':row['service']}]} for name,key in [('P99Latency','p99_ms'),('ErrorRate','error_rate'),('HeartbeatAge','heartbeat_age_seconds')]])
