
# AWS Example (SAM): API Gateway + Lambda + SQS + DynamoDB


Use `RUN_MODE=aws` to work with the serverless stack.

sam build
sam deploy --guided --parameter-overrides BasicAuthUser=${BASIC_AUTH_USER:-admin} BasicAuthPass=${BASIC_AUTH_PASS:-admin123}

## Quick Start

```bash
cd aws-sam
sam build
sam deploy --guided --parameter-overrides BasicAuthUser=${BASIC_AUTH_USER:-admin} BasicAuthPass=${BASIC_AUTH_PASS:-admin123}
```


`ApiUrl` is printed in the outputs.


## Local API

```bash
cd aws-sam
sam build
sam local start-api   # http://127.0.0.1:3000
```
