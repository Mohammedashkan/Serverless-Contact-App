# 🚀 Serverless Contact Form on AWS

A fully **serverless** contact-form application. The user submits a form in the
browser; the data is saved into a NoSQL database — with **no servers to manage**.

![Architecture](architecture.png)

---

## 🏗️ Architecture

```
┌──────────┐     HTTPS      ┌──────────────┐   invoke    ┌──────────┐  put_item  ┌──────────┐
│ Browser  │ ─────────────▶ │ API Gateway  │ ──────────▶ │  Lambda  │ ─────────▶ │ DynamoDB │
│ (form)   │ ◀───────────── │  /dev (ANY)  │ ◀────────── │ (Python) │            │  (NoSQL) │
└──────────┘    HTML resp   └──────────────┘             └──────────┘            └──────────┘
```

| Step | What happens |
|:----:|--------------|
| 1 | The user opens the **Invoke URL** → API Gateway → Lambda returns `contactus.html` (the form). |
| 2 | User fills the form and clicks **Submit** → a `POST` is sent to `/dev`. |
| 3 | **Lambda** URL-decodes the fields and calls `put_item` → the row is stored in **DynamoDB**. |
| 4 | Lambda returns `success.html` → the browser shows the **Thank You** page. |

### Why this is "serverless"
- **No EC2 / no servers** to provision, patch, or scale.
- **API Gateway, Lambda, and DynamoDB** are all fully managed AWS services.
- **Pay-per-use** — you pay only for actual requests, not idle time.
- **Auto-scaling** — handles 1 or 1,000,000 submissions automatically.

---

## 📁 Project Files

| File | Description |
|------|-------------|
| `lambda_function.py` | AWS Lambda handler (Python). Serves the form on `GET`, saves to DynamoDB on `POST`. |
| `contactus.html` | Frontend contact form (First Name, Last Name, Email, Message). |
| `success.html` | "Thank You" confirmation page shown after a successful submission. |
| `deployment.zip` | Ready-to-upload Lambda package (the 3 files above). |
| `architecture.png` | The architecture diagram shown at the top of this README. |
| `DEPLOYMENT_GUIDE.md` | Step-by-step AWS console deployment instructions. |
| `make_diagram.py` | Script that regenerates `architecture.png`. |

> ℹ️ `boto3` is **pre-installed** in the AWS Lambda Python runtime — it is intentionally **not** included in the zip.

---

## 🔑 Key Implementation Details

### How the Lambda works
```python
def route(http_method, raw_body):
    if http_method == "GET":
        return serve_html("contactus.html")     # show the form
    if http_method == "POST":
        fields = parse_form(raw_body)            # decode form fields
        save_to_dynamodb(fields)                 # write to NoSQL DB
        return serve_html("success.html")        # thank-you page
```

### Proper form decoding
The submitted form arrives as `application/x-www-form-urlencoded`, e.g.
```
fname=Ashkan&lname=Z&email=a%40b.com&message=Hello+world
```
The Lambda uses `urllib.parse.parse_qs` so that `a%40b.com` is correctly stored as
`a@b.com` and `+` becomes a space — emails and messages are saved **cleanly**.

### DynamoDB item structure
Each submission is stored as one item with a unique partition key:
```json
{
  "message_id": "1719345600123",
  "first_name": "Mohamed",
  "last_name": "Ashkan",
  "email": "ashkan@example.com",
  "message": "Hello from the serverless form!",
  "submitted_at": "2026-06-25 19:45:01"
}
```

---

## ✅ Quick Deploy (summary)

> Full instructions: see **[`DEPLOYMENT_GUIDE.md`](DEPLOYMENT_GUIDE.md)**.

1. **DynamoDB** → Create table `ContactMessages`, partition key `message_id` (String).
2. **Lambda** → Create `ContactFormFunction` (Python 3.12) → upload `deployment.zip`
   → attach `AmazonDynamoDBFullAccess` → add env var `TABLE_NAME = ContactMessages`.
3. **API Gateway** → REST API → resource `/dev` → method `ANY` (Lambda proxy)
   → deploy to stage `dev`.
4. Open the **Invoke URL** → fill the form → submit → see **Thank You** →
   verify the row in DynamoDB. ✅

---

## 📸 Assignment Submission Checklist

The task requires a screenshot shared in the group. Capture:

- [ ] The contact form open in the browser (GET works).
- [ ] The Thank-You page after submitting (POST works).
- [ ] The stored item in DynamoDB → *Tables → Explore table items* (DB works).
- [ ] *(Bonus)* The architecture diagram above.

---

## 🧹 Cleanup (optional)

To avoid any charges after grading: delete the **API Gateway**, the **Lambda
function**, and the **DynamoDB table**. All three are pay-as-you-go, so costs are
near zero, but cleanup is good cloud hygiene.

---

### Credits
Frontend design adapted from the course reference project.
*An AWS Project — Serverless Architecture.*
