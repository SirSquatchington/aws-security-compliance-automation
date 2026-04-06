import boto3
import json
import os
from datetime import datetime, timedelta

sns_client = boto3.client('sns')
SNS_TOPIC_ARN = os.environ['SNS_TOPIC_ARN']

def lambda_handler(event, context):
    detail = event.get('detail', {})
    findings = detail.get('findings', [{}])
    finding = findings[0]
    
    title = finding.get('Title', 'Unknown violation')
    description = finding.get('Description', 'No description available')
    severity = finding.get('Severity', {}).get('Label', 'UNKNOWN')
    account_id = finding.get('AwsAccountId', 'Unknown account')
    resource = finding.get('Resources', [{}])[0].get('Id', 'Unknown resource')
    
    deadline = (datetime.utcnow() + timedelta(days=7)).strftime('%Y-%m-%d')
    
    message = f"""
Security Compliance Violation Detected
=======================================

Account ID: {account_id}
Severity: {severity}
Violation: {title}

Description:
{description}

Affected Resource:
{resource}

Remediation Required By: {deadline}

Please review and remediate this finding in AWS Security Hub:
https://console.aws.amazon.com/securityhub/

This is an automated notification. Please do not reply to this message.
    """
    
    subject = f"[{severity}] Security Compliance Violation - Account {account_id}"
    
    sns_client.publish(
        TopicArn=SNS_TOPIC_ARN,
        Message=message,
        Subject=subject
    )
    
    return {
        'statusCode': 200,
        'body': json.dumps('Notification sent successfully')
    }
