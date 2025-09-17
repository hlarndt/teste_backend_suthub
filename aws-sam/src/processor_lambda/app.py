import json
import os
import time
from datetime import datetime
import boto3

dynamodb = boto3.resource("dynamodb")
age_groups_table = dynamodb.Table(os.getenv("DDB_TABLE_AGE_GROUPS", "AgeGroups"))
enrollments_table = dynamodb.Table(os.getenv("DDB_TABLE_ENROLLMENTS", "Enrollments"))

def _age_fits_group(age: int) -> bool:
    resp = age_groups_table.scan()
    for g in resp.get("Items", []):
        if int(g["min_age"]) <= age <= int(g["max_age"]):
            return True
    return False

def handler(event, context):
    for record in event.get("Records", []):
        start = time.time()
        body_str = record["body"]
        try:
            payload = json.loads(body_str)
        except Exception:
            payload = eval(body_str)  # simplified fallback for test inputs

        age = int(payload["age"])
        cpf = payload["cpf"]

        if _age_fits_group(age):
            status = "APPROVED"; reason = None
        else:
            status = "REJECTED"; reason = "No matching age group"

        now = datetime.utcnow().isoformat()
        enrollments_table.update_item(
            Key={"cpf": cpf},
            UpdateExpression="SET #s=:s, #r=:r, #u=:u",
            ExpressionAttributeNames={"#s":"status","#r":"reason","#u":"updated_at"},
            ExpressionAttributeValues={":s":status,":r":reason,":u":now},
        )

        elapsed = time.time() - start
        rem = 2.0 - elapsed
        if rem > 0:
            time.sleep(rem)

    return {"status":"ok"}
