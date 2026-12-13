terraform {
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.0" }
  }
}
provider "aws" { region = "us-east-1" }
resource "aws_dynamodb_table" "jobs" {
  name = "cloudsync-jobs"
  billing_mode = "PAY_PER_REQUEST"
  hash_key = "id"
  attribute {
    name = "id"
    type = "S"
  }
}
resource "aws_sqs_queue" "dlq" { name = "cloudsync-dlq" }
resource "aws_sqs_queue" "jobs" {
  name = "cloudsync-jobs"
  visibility_timeout_seconds = 180
  redrive_policy = jsonencode({deadLetterTargetArn=aws_sqs_queue.dlq.arn,maxReceiveCount=5})
}
resource "aws_iam_role" "lambda" {
  name = "cloudsync-lambda"
  assume_role_policy = jsonencode({Version="2012-10-17",Statement=[{Effect="Allow",Principal={Service="lambda.amazonaws.com"},Action="sts:AssumeRole"}]})
}
resource "aws_iam_role_policy" "access" {
  role = aws_iam_role.lambda.id
  policy = jsonencode({Version="2012-10-17",Statement=[{Effect="Allow",Action=["dynamodb:GetItem","dynamodb:PutItem","dynamodb:UpdateItem"],Resource=aws_dynamodb_table.jobs.arn},{Effect="Allow",Action=["sqs:SendMessage","sqs:ReceiveMessage","sqs:DeleteMessage","sqs:GetQueueAttributes","sqs:ChangeMessageVisibility"],Resource=aws_sqs_queue.jobs.arn},{Effect="Allow",Action=["logs:CreateLogGroup","logs:CreateLogStream","logs:PutLogEvents"],Resource="arn:aws:logs:*:*:log-group:/aws/lambda/cloudsync-*"}]})
}
resource "aws_lambda_function" "functions" {
  for_each = {api="app.handler",worker="worker.handler"}
  function_name = "cloudsync-${each.key}"
  role = aws_iam_role.lambda.arn
  handler = each.value
  runtime = "python3.12"
  filename = "${path.module}/../lambda.zip"
  source_code_hash = filebase64sha256("${path.module}/../lambda.zip")
  timeout = 30
  environment {
    variables = {TABLE_NAME=aws_dynamodb_table.jobs.name,QUEUE_URL=aws_sqs_queue.jobs.url}
  }
  depends_on = [aws_iam_role_policy.access]
}
resource "aws_lambda_event_source_mapping" "jobs" {
  event_source_arn = aws_sqs_queue.jobs.arn
  function_name = aws_lambda_function.functions["worker"].arn
  function_response_types = ["ReportBatchItemFailures"]
}
resource "aws_apigatewayv2_api" "api" {
  name = "cloudsync"
  protocol_type = "HTTP"
}
resource "aws_apigatewayv2_integration" "api" {
  api_id = aws_apigatewayv2_api.api.id
  integration_type = "AWS_PROXY"
  integration_uri = aws_lambda_function.functions["api"].invoke_arn
  payload_format_version = "2.0"
}
resource "aws_apigatewayv2_route" "default" {
  api_id = aws_apigatewayv2_api.api.id
  route_key = "$default"
  target = "integrations/${aws_apigatewayv2_integration.api.id}"
}
resource "aws_apigatewayv2_stage" "default" {
  api_id = aws_apigatewayv2_api.api.id
  name = "$default"
  auto_deploy = true
}
resource "aws_lambda_permission" "gateway" {
  statement_id = "GatewayInvoke"
  action = "lambda:InvokeFunction"
  function_name = aws_lambda_function.functions["api"].function_name
  principal = "apigateway.amazonaws.com"
  source_arn = "${aws_apigatewayv2_api.api.execution_arn}/*/*"
}
resource "aws_cloudwatch_metric_alarm" "dlq" {
  alarm_name = "cloudsync-dlq"
  namespace = "AWS/SQS"
  metric_name = "ApproximateNumberOfMessagesVisible"
  dimensions = {QueueName=aws_sqs_queue.dlq.name}
  statistic = "Maximum"
  period = 60
  evaluation_periods = 1
  threshold = 0
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data = "notBreaching"
}
output "url" { value = aws_apigatewayv2_api.api.api_endpoint }
