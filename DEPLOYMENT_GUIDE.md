# Serverless Contact Form — AWS Deployment Guide

**Architecture:** `Frontend (HTML form) → API Gateway → Lambda → DynamoDB (NoSQL)`

```
┌────────────┐     HTTPS      ┌──────────────┐   invoke   ┌─────────┐   put_item   ┌──────────┐
│  Browser   │ ─────────────▶ │ API Gateway  │ ─────────▶ │ Lambda  │ ───────────▶ │ DynamoDB │
│ contactus  │                │  /dev (ANY)  │            │ (Python)│              │  Table   │
│ .html form │ ◀───────────── │              │ ◀───────── │         │              │ NoSQL    │
└────────────┘    200 OK      └──────────────┘   return   └─────────┘              └──────────┘
                                  ▲                                                ▲
                                  └── serves contactus.html (GET) / success.html (POST)
```

The Lambda function does **three jobs**:
1. **GET** → returns `contactus.html` (the form).
2. **POST** → reads the form fields, saves them to DynamoDB, then returns `success.html`.
3. Reads the HTML files from the deployment package (same zip).

---

## Files in this project

| File | Purpose |
|------|---------|
| `lambda_function.py` | The AWS Lambda handler (Python). |
| `contactus.html` | Frontend form shown on GET. |
| `success.html` | Thank-you page shown after POST. |
| `DEPLOYMENT_GUIDE.md` | This guide. |

> **About `boto3`**: It is pre-installed in the AWS Lambda Python runtime — do **not** include it in your zip unless you are told to.

---

## STEP 1 — Create the DynamoDB table (NoSQL database)

1. Open the AWS Console → search **DynamoDB**.
2. Click **Create table**.
3. Fill in:
   - **Table name:** `ContactMessages`
   - **Partition key:** `message_id`  → type **String**
   - **Table settings:** *Default* (leave as is).
4. Scroll down → **Create table**.

Wait until the status becomes **Active**.

> The table is serverless — you pay only for what you use. This is the "NoSQL database" part of the assignment.

---

## STEP 2 — Create the Lambda function

1. Open the AWS Console → search **Lambda** → **Create function**.
2. Choose **Author from scratch**.
3. Fill in:
   - **Function name:** `ContactFormFunction`
   - **Runtime:** `Python 3.12` (or any Python 3.x available)
   - **Architecture:** `x86_64`
   - **Execution role:** *Create a new role with basic Lambda permissions*.
4. Click **Create function**.

### Add DynamoDB permission to the role
1. In the function page → **Configuration** tab → **Permissions** → click the **role** link (opens IAM).
2. Click **Add permissions** → **Attach policies**.
3. Search for and tick **`AmazonDynamoDBFullAccess`** (for a class project this is fine).
4. Click **Add permissions**.

### Add the environment variable
1. Back in the Lambda function → **Configuration** → **Environment variables** → **Edit**.
2. Add:
   - Key: `TABLE_NAME`
   - Value: `ContactMessages`
3. **Save**.

---

## STEP 3 — Upload the code

### Option A — Upload the zip (recommended)
1. In this folder, select `lambda_function.py`, `contactus.html`, `success.html`.
2. Compress (zip) those **three files together**. ⚠️ Zip the *files*, not the folder.
   - On Windows: select the 3 files → right-click → **Send to → Compressed (zipped) folder**.
3. In the Lambda console → **Code** → **Upload from** → **.zip file** → choose your zip → **Save**.

### Option B — Paste + add files in the editor
1. Open `lambda_function.py` and paste the code, Save.
2. **File → New file** → name it `contactus.html`, paste contents, Save.
3. Repeat for `success.html`.
4. **Deploy**.

---

## STEP 4 — Create the API Gateway

This exposes the Lambda to the internet so the browser can reach it.

1. Open the AWS Console → search **API Gateway**.
2. Choose **Build** under **REST API** (not private).
3. **Create API**:
   - **Protocol:** REST
   - **Create new API:** New API
   - **API name:** `ContactFormAPI`
   - **Endpoint type:** Regional
   - **Create API**.
4. **Actions → Create Resource**:
   - Resource name / path: `dev`  → **Create Resource**.
5. With `/dev` selected → **Actions → Create Method** → choose **`ANY`**:
   - Integration type: **Lambda Function**
   - Use Lambda Proxy integration: ✅ ticked
   - Lambda function: `ContactFormFunction`
   - **Save** (confirm the permission pop-up).
6. **Actions → Deploy API**:
   - **Deployment stage:** `[New Stage]`
   - **Stage name:** `dev`
   - **Deploy**.

You will see an **Invoke URL** at the top, something like:

```
https://abc123.execute-api.us-east-1.amazonaws.com/dev
```

> This is exactly why the form in `contactus.html` uses `<form action="/dev" method="post">` — the `/dev` path matches the resource + stage you just created.

---

## STEP 5 — Test it

1. Copy your **Invoke URL** and open it in a browser (append nothing).
   - You should see the **Contact Us** form. (GET works ✅)
2. Fill in the form → **Submit**.
   - You should see the **Thank You** page. (POST works ✅)
3. Open **DynamoDB → Tables → `ContactMessages` → Explore table items**.
   - You will see your submitted row. (Database works ✅)

---

## STEP 6 — Screenshot for the assignment 📸

Capture these screenshots (the task says: *"one screenshot you have to collect once your assignment is completed and share in the group"*):

1. The contact form open in the browser.
2. The Thank You page after submitting.
3. The item stored in the DynamoDB table (Explore table items).

Share in the group as instructed.

---

## How the form data flows (summary)

1. User fills the form and clicks **Submit**.
2. Browser sends a `POST` to `https://<api-id>.execute-api.<region>.amazonaws.com/dev`
   with body `fname=Ashkan&lname=Z&email=a%40b.com&message=Hello`.
3. **API Gateway** forwards it to **Lambda** inside the `event` object.
4. Lambda:
   - URL-decodes the fields (`a%40b.com` → `a@b.com`),
   - calls `table.put_item(...)` → row is saved in **DynamoDB**,
   - returns `success.html` as the response body.
5. **API Gateway** returns that HTML → browser shows **Thank You**.

---

## Troubleshooting

| Problem | Likely cause / fix |
|---------|--------------------|
| `ModuleNotFoundError: boto3` | You are not in the AWS Lambda runtime. boto3 comes preinstalled — do not add it to the zip. |
| Form submits but `500` / error JSON | The Lambda role lacks DynamoDB permission → add `AmazonDynamoDBFullAccess`. |
| `ResourceNotFoundException` on table | `TABLE_NAME` env var doesn't match the real table name (`ContactMessages`). |
| Page not found (404) | You opened the root URL without `/dev`, or forgot to **Deploy API**. |
| Email shows as `a%40b.com` in DB | You are running the **original** zip's Lambda. This improved version URL-decodes properly. |
| Garbled `&` / `=` in messages | Same as above — fixed in this version. |

---

## Clean up (optional, avoids charges)

When you no longer need it: delete the **API Gateway**, the **Lambda function**, and the **DynamoDB table**. All three are serverless/pay-as-you-go, so costs are near zero, but cleanup is good practice.
