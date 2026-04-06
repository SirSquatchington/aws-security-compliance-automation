# aws-security-compliance-automation

Event-driven security compliance notification system built on AWS Security Hub, EventBridge, Lambda, and SNS. This is the fifth and final project in my SRE portfolio — and the one I'm most proud of, because it's a sanitized rebuild of something I actually built and ran in production at a Fortune 1000 company.

---

## What It Does

When AWS Security Hub detects a HIGH or CRITICAL severity finding, this system automatically:

1. Detects the finding via an EventBridge rule
2. Triggers a Lambda function that parses the finding details
3. Formats a notification email with the violation, affected resource, and a remediation deadline
4. Sends that email to the account owner via SNS

The whole thing is serverless and event-driven — no polling, no cron jobs, no manual intervention. A finding comes in, an email goes out within seconds.

---

## Why I Built It

In my last role I built a version of this system for a Fortune 1000 company. We were one of the earliest AWS adopters in the organization and had accumulated a lot of compliance debt over the years — resources that were technically within our network perimeter but not following security best practices.

The specific trigger that started the project was public S3 buckets. They weren't exposed to the internet, but they were open to any internal user, which meant a misconfiguration or a disgruntled employee could cause serious damage. We used Security Hub to detect these and similar issues, and I built the notification pipeline to automatically alert account owners with exactly what was wrong and when we expected it fixed.

This is a personal account rebuild of that system — sanitized, documented, and deployable from scratch.

---

## Architecture

```
AWS Security Hub
      |
      | Finding detected (HIGH or CRITICAL severity)
      |
AWS EventBridge (Rule: security-hub-compliance-rule)
      |
      | Event pattern match
      |
AWS Lambda (security-compliance-notifier)
      |
      | Parse finding, format message, set deadline
      |
AWS SNS (security-compliance-notifications topic)
      |
      | Email delivery
      |
Account Owner Inbox
```

---

## The Notification

Every notification includes:

- **Account ID** — which AWS account the violation was found in
- **Severity** — HIGH or CRITICAL
- **Violation title** — what Security Hub flagged
- **Description** — detailed explanation of the issue
- **Affected resource** — the specific ARN of the resource in violation
- **Remediation deadline** — 7 days from detection

This gives the account owner everything they need to act without having to dig around in the AWS console themselves.

---

## AWS Services Used

- **Security Hub** — aggregates findings from GuardDuty and other sources
- **GuardDuty** — threat detection feeding into Security Hub
- **EventBridge** — event routing, triggers Lambda on matching findings
- **Lambda** — serverless function that formats and sends notifications
- **SNS** — notification delivery via email subscription
- **IAM** — least privilege role for Lambda to publish to SNS

---

## Setup

### Prerequisites

- AWS account with Security Hub and GuardDuty enabled
- Python 3.12+
- An email address to subscribe to the SNS topic

### Steps

**1. Create an SNS topic**
```
Name: security-compliance-notifications
Type: Standard
```
Subscribe your email address and confirm the subscription from the confirmation email.

**2. Deploy the Lambda function**

Create a Lambda function named `security-compliance-notifier` with Python 3.12+ runtime. Paste the contents of `lambda_function.py` into the code editor and deploy.

Add an environment variable:
```
Key:   SNS_TOPIC_ARN
Value: arn:aws:sns:us-east-1:YOUR_ACCOUNT_ID:security-compliance-notifications
```

Attach `AmazonSNSFullAccess` to the Lambda execution role.

**3. Create an EventBridge rule**

Use the following event pattern:
```json
{
  "source": ["aws.securityhub"],
  "detail-type": ["Security Hub Findings - Imported"],
  "detail": {
    "findings": {
      "Severity": {
        "Label": ["HIGH", "CRITICAL"]
      }
    }
  }
}
```

Set the target to your Lambda function.

**4. Test it**

Use the Lambda test event in `test_event.json` to simulate a Security Hub finding and confirm you receive the notification email.

---

## What I Ran Into

**SNS subscription confirmation** — Easy one to miss. AWS sends a confirmation email when you subscribe an address to an SNS topic and the subscription stays in "pending" state until you click it. The Lambda function ran successfully but no emails arrived until I confirmed the subscription.

**EventBridge discrepancy warning** — The new EventBridge console flagged a discrepancy between the event pattern JSON and the triggering events section. It looked like an error but was actually AWS asking which one should be the source of truth. Selecting "Overwrite triggering events with the event pattern" resolved it.

**Severity filtering** — In the original system at my last job we initially received notifications for every finding regardless of severity, which created alert fatigue fast. Filtering to HIGH and CRITICAL only means every notification that arrives is actually worth acting on. LOW and MEDIUM findings are still visible in Security Hub but don't generate noise.

---

## Real World Context

The original version of this system at my last job was triggered specifically by public S3 bucket findings. The buckets weren't exposed to the internet — they sat behind our internal network — but open internal access still represented a real risk. A misconfigured permission or a disgruntled employee could cause significant damage.

The insight that drove the project was that internal-only doesn't mean safe. Defense in depth means you don't rely on your network perimeter as the only security control. Least privilege access at the resource level is its own layer, and this system enforced it by making violations impossible to ignore.

---

## Technologies Used

- AWS Security Hub
- AWS GuardDuty
- AWS EventBridge
- AWS Lambda (Python 3.14)
- AWS SNS
- AWS IAM
