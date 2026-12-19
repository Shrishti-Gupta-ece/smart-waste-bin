"""AWS Lambda: IoT Core rule -> Lambda -> SNS email/SMS when a bin is >= 80% full.
Env var: TOPIC_ARN (SNS topic).   Event example: {"id":"BIN-001","level":92}"""
import json, os
import boto3

sns = boto3.client("sns")
THRESHOLD = 80

def lambda_handler(event, context):
    level = float(event.get("level", 0))
    bin_id = event.get("id", "unknown")
    if level < THRESHOLD:
        return {"statusCode": 200, "body": json.dumps({"alert": False})}
    sns.publish(TopicArn=os.environ["TOPIC_ARN"],
                Subject=f"Smart Bin Alert: {bin_id}",
                Message=f"{bin_id} is {level:.0f}% full. Please schedule pickup.")
    return {"statusCode": 200, "body": json.dumps({"alert": True, "bin": bin_id})}
