#!/bin/sh
set -e
awslocal dynamodb create-table --table-name cloudsync-jobs --attribute-definitions AttributeName=id,AttributeType=S --key-schema AttributeName=id,KeyType=HASH --billing-mode PAY_PER_REQUEST
DLQ=$(awslocal sqs create-queue --queue-name cloudsync-dlq --query QueueUrl --output text)
ARN=$(awslocal sqs get-queue-attributes --queue-url "$DLQ" --attribute-names QueueArn --query Attributes.QueueArn --output text)
ATTR=$(python -c 'import json,sys; print(json.dumps({"VisibilityTimeout":"60","RedrivePolicy":json.dumps({"deadLetterTargetArn":sys.argv[1],"maxReceiveCount":5})}))' "$ARN")
awslocal sqs create-queue --queue-name cloudsync-jobs --attributes "$ATTR"
