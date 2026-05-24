import json
import os

import boto3

EC2_REGION = os.environ.get("EC2_REGION", "ap-northeast-1")
INSTANCE_ID = os.environ.get("INSTANCE_ID")

ec2_client = boto3.client("ec2", region_name=EC2_REGION)


def lambda_handler(event, context):
    if not INSTANCE_ID:
        return {
            "statusCode": 500,
            "body": json.dumps(
                {"error": "Environment variable INSTANCE_ID is not set."}
            ),
        }

    try:
        response = ec2_client.start_instances(InstanceIds=[INSTANCE_ID])
        return {
            "statusCode": 200,
            "body": json.dumps(
                {
                    "message": f"Instance {INSTANCE_ID} start initiated",
                    "response": response,
                },
                default=str,
            ),
        }
    except Exception as error:
        print(f"Error starting instance: {error}")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(error)}),
        }