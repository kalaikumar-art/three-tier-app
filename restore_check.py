import sys, json, boto3, psycopg2
s = json.loads(boto3.client("secretsmanager", region_name="ap-south-1").get_secret_value(SecretId="notes/db")["SecretString"])
c = psycopg2.connect(host=sys.argv[1], port=5432, dbname=s["dbname"], user=s["username"], password=s["password"], connect_timeout=10)
cur = c.cursor()
cur.execute("SELECT id, body FROM notes ORDER BY id")
print("RESTORED DB NOTES:", cur.fetchall())