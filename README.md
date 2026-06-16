# Serverless Generative AI Blog Generator on AWS

## 📖 Project Overview
This project is an end-to-end Generative AI application built entirely on the AWS Cloud. It provides a serverless RESTful API that accepts a user-defined topic and automatically generates a 200-word blog post.

The generated content is dynamically created using Meta's Llama 2 Foundation Model and is automatically archived as a text file in cloud storage.

## 🧠 Technical Concepts & Architecture
The architecture is fully serverless, meaning there are no servers or clusters to provision or manage, and it automatically scales based on demand.

* **Amazon API Gateway:** Acts as the entry point for the application. It provides an HTTP API endpoint that securely routes incoming REST requests directly to the backend processing logic.

* **AWS Lambda:** The core serverless compute service running on a Python 3.14 runtime. It captures the API event, extracts the requested `blog_topic`, formats the prompt using specific Google Gemma 3 model usage instructions  and coordinates the interaction between the AI model and cloud storage.

* **Amazon Bedrock:** A fully managed service that provides access to industry-leading foundation models. This project utilizes the **google.gemma-3-12b-it** (`google.gemma-3-12b-it`) to execute the text generation based on parameters like `max_gen_length`, `temperature`, and `top_p`.

* **Amazon S3 (Simple Storage Service):** Highly scalable object storage used to archive the AI-generated blog posts. The Lambda function automatically saves the output as a timestamped `.txt` file into a specific bucket folder.

* **Amazon CloudWatch:** Provides monitoring and observability. All executions and potential errors (such as IAM permission denials) are logged directly to CloudWatch log groups for easy debugging.

* **Boto3 & Custom Layers:** `boto3` is the AWS SDK for Python. Because the default AWS Lambda environment often contains an older version of `boto3` that cannot interact with Amazon Bedrock, a **Custom Lambda Layer** containing the latest `boto3` library is required.

---

## 🚀 Deployment Guide

Follow these steps to deploy the infrastructure on your AWS account:

### 1. Request Foundation Model Access
Before building, you must grant your AWS account access to the necessary AI models.

1. Navigate to the **Amazon Bedrock** console in the `us-west-1` region.
2. Click on **Manage model access**.
3. Select the **Google Gemma 3** model and click **Save changes**.

### 2. Create the Destination S3 Bucket
1. Go to the **Amazon S3** console and click **Create bucket**.
![alt text](<sns/Screenshot 2026-06-16 at 12.46.08 PM.png>)
2. Provide a **globally unique** name for your bucket (e.g., `your-unique-bedrock-course-bucket`).
3. Note this exact bucket name, as you will need to add it to your Python code.
![alt text](<sns/Screenshot 2026-06-16 at 12.47.56 PM.png>)
### 3. Create a Custom Boto3 Layer
Lambda needs the latest version of `boto3` to interact with Bedrock.

1. On your local machine, create an empty folder named `python`.
2. Install the library into this folder using the terminal:

   ```bash
   pip install boto3 -t python/
   ```

3. Compress the `python` folder into a zip file named `boto3_layer.zip`.
4. In the AWS Lambda console, go to **Layers** > **Create layer**. Upload your zip file, select **Python 3.14** as the compatible runtime, and create the layer.
### 4. Configure the AWS Lambda Function
1. In the AWS Lambda console, create a new function (e.g., `AWS_Bedrock_App`) and select the **Python 3.14** runtime.
2. **Attach the Layer:** Scroll to the bottom of your function page, click **Add a layer**, select **Custom layers**, and add the `boto3` layer you just created.
![alt text](<sns/Screenshot 2026-06-16 at 1.19.02 PM.png>)
3. **Update Timeout:** Go to **Configuration** > **General configuration** and increase the timeout to **3 minutes** to allow the AI model enough time to generate the text.
4. **IAM Permissions:** Go to your function's Execution Role. Ensure the role has policies attached that allow `bedrock:InvokeModel` and `s3:PutObject`.

   > **Note:** For quick testing, `AdministratorAccess` can be attached, but strict least-privilege permissions are recommended for production environments.

5. **Upload Code:** Paste your Python logic into the `lambda_function.py` file, making sure to update the `S3_BUCKET_NAME` variable to match the bucket you created, and click **Deploy**.
![alt text](<sns/Screenshot 2026-06-16 at 1.18.17 PM.png>)
### 5. Setup Amazon API Gateway
1. Open **API Gateway** and create a new **HTTP API**.
2. Add a new route with a **POST** method and define the path as `/blog_generation`.
3. Click **Attach integration**, select your Lambda function, and save.
4. Go to **Stages**, create a deployment stage (e.g., `Dev`), and deploy the API.
5. Copy the **Invoke URL** provided.

---

## 🧪 Testing the Application

Once deployed, you can test the entire end-to-end flow using an API client like **Postman**.

1. Open Postman and create a new **POST** request.
2. Paste your API Gateway Invoke URL and append your route:

   ```
   https://<your-api-id>.execute-api.us-east-1.amazonaws.com/Dev/blog_generation
   ```

3. Navigate to the **Body** tab, select **raw**, and choose **JSON** format.
4. Input the following test payload:

   ```json
   {
     "blog_topic": "machine learning and generative AI"
   }
   ```

## Output
![alt text](<sns/Screenshot 2026-06-16 at 12.47.00 PM.png>)