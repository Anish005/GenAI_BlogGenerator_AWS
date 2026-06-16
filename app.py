import boto3
import botocore.config
import json

from datetime import datetime


def blog_generate_using_bedrock(blogtopic: str) -> str:

    try:

        bedrock = boto3.client(
            "bedrock-runtime",
            region_name="us-west-1",
            config=botocore.config.Config(
                read_timeout=300,
                retries={"max_attempts": 3}
            )
        )

        response = bedrock.converse(
            modelId="google.gemma-3-12b-it",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "text": f"Write a professional blog of around 200 words on the topic: {blogtopic}"
                        }
                    ]
                }
            ],
            inferenceConfig={
                "maxTokens": 512,
                "temperature": 0.5,
                "topP": 0.9
            }
        )

        blog_text = response["output"]["message"]["content"][0]["text"]

        return blog_text

    except Exception as e:
        print(f"Error generating blog: {str(e)}")
        return ""


def save_blog_details_s3(s3_key, s3_bucket, generated_blog):

    s3 = boto3.client("s3")

    try:

        s3.put_object(
            Bucket=s3_bucket,
            Key=s3_key,
            Body=generated_blog.encode("utf-8"),
            ContentType="text/plain"
        )

        print("Blog saved successfully to S3")

    except Exception as e:
        print(f"Error saving blog to S3: {str(e)}")


def lambda_handler(event, context):

    try:

        if "body" in event:
            request_body = json.loads(event["body"])
        else:
            request_body = event

        blogtopic = request_body["blog_topic"]

        generated_blog = blog_generate_using_bedrock(blogtopic)

        if generated_blog:

            current_time = datetime.now().strftime("%Y%m%d_%H%M%S")

            s3_key = f"blog-output/{current_time}.txt"

            s3_bucket = "awsbedrockycourse1"

            save_blog_details_s3(
                s3_key,
                s3_bucket,
                generated_blog
            )

            return {
                "statusCode": 200,
                "body": json.dumps({
                    "message": "Blog generated successfully",
                    "s3_key": s3_key
                })
            }

        else:

            return {
                "statusCode": 500,
                "body": json.dumps({
                    "message": "Blog generation failed"
                })
            }

    except Exception as e:

        print(f"Lambda Error: {str(e)}")

        return {
            "statusCode": 500,
            "body": json.dumps({
                "error": str(e)
            })
        }