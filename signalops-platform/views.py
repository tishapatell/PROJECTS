import os,json,uuid,math,csv,io
from datetime import datetime,timezone
from django.http import JsonResponse,HttpResponse
from django.urls import path
from django.views.decorators.csrf import csrf_exempt
from pymongo import MongoClient
import boto3
collection=MongoClient(os.getenv('MONGO_URL','mongodb://mongo:27017')).signalops.measurements
def validate(data):
    frequency=float(data['frequency']); rssi=float(data['rssi']); snr=float(data['snr']); device=str(data['device']).strip()
    if not device or len(device)>100 or not all(map(math.isfinite,[frequency,rssi,snr])) or not 1<=frequency<=100000 or not -150<=rssi<=0 or not -50<=snr<=100: raise ValueError('Invalid measurement')
    return dict(device=device,frequency=frequency,rssi=rssi,snr=snr,passed=rssi>=-80 and snr>=20)
@csrf_exempt
def measurements(request):
    if request.method=='GET': return JsonResponse(list(collection.find({}, {'_id':0}).sort('timestamp',-1).limit(500)),safe=False)
    if request.method!='POST': return JsonResponse({'error':'Method not allowed'},status=405)
    try: row=validate(json.loads(request.body));row.update(id=str(uuid.uuid4()),timestamp=datetime.now(timezone.utc).isoformat())
    except (ValueError,KeyError,TypeError): return JsonResponse({'error':'Invalid measurement'},status=400)
    collection.insert_one(row.copy());return JsonResponse(row,status=201)
def summary(request):
    rows=list(collection.aggregate([{'$group':{'_id':'$device','count':{'$sum':1},'avg_rssi':{'$avg':'$rssi'},'passed':{'$sum':{'$cond':['$passed',1,0]}}}}]));return JsonResponse(rows,safe=False)
@csrf_exempt
def export(request):
    if request.method!='POST': return JsonResponse({'error':'Method not allowed'},status=405)
    out=io.StringIO();writer=csv.DictWriter(out,fieldnames=['id','device','frequency','rssi','snr','passed','timestamp']);writer.writeheader();writer.writerows(collection.find({}, {'_id':0}).limit(10000));key='reports/'+str(uuid.uuid4())+'.csv'
    s3=boto3.client('s3',endpoint_url=os.getenv('AWS_ENDPOINT_URL'),region_name='us-east-1');s3.put_object(Bucket=os.getenv('BUCKET','signalops-reports'),Key=key,Body=out.getvalue().encode(),ContentType='text/csv');return JsonResponse({'key':key})
urlpatterns=[path('api/measurements',measurements),path('api/summary',summary),path('api/export',export)]
