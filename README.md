# 3-Tier Notes App on AWS (Terraform)

A simple Python (Flask) notes app on AWS, built entirely with Terraform in `ap-south-1` (Mumbai).

## Architecture
- **Network:** 1 VPC, 2 Availability Zones, 6 subnets (public, app, database), internet gateway, one NAT gateway
- **Web tier:** Application Load Balancer in the public subnets
- **App tier:** Auto Scaling group (min 2, max 4, t3.micro) in the private app subnets, health checked through the ALB
- **Data tier:** RDS PostgreSQL 16 in the private database subnets, encrypted, not public
- **Security:** Security groups chain internet -> ALB (80) -> app (5000) -> database (5432). The app reads the DB password from Secrets Manager through an IAM role, so no secrets are in the code
- **Monitoring:** CloudWatch dashboard, 4 alarms (unhealthy hosts, ALB 5xx, server CPU, DB CPU), SNS email alerts
- **CI:** GitHub Actions runs `terraform fmt`, `init` and `validate` on every push

## Files
| File | Purpose |
|---|---|
| `main.tf` | VPC, subnets, routing, budget alert |
| `sg.tf` | Security groups |
| `iam.tf` | EC2 role and instance profile |
| `alb.tf` | Load balancer, target group, listener |
| `asg.tf` | Launch template, Auto Scaling group, scaling policy |
| `rds.tf` | Database, Secrets Manager, secret access policy |
| `cloudwatch.tf` | Alarms, SNS topic, dashboard |
| `user_data.sh` | Server startup script (installs and runs the app) |
| `restore_check.py` | Proves restored database contents |

## Deploy
```
terraform init
terraform apply -var="alert_email=YOU@example.com" -var="enable_nat=true"
```
Destroy with `terraform destroy` using the same variables. The NAT gateway, ALB and RDS bill hourly.

## Proof of resilience (6 Dec 2026)
| Test | Result |
|---|---|
| Instance failure | Terminated one of 2 servers. The app kept returning HTTP 200 and Auto Scaling replaced the server in about 3 minutes |
| Load test | Lowered scaling target to 15% CPU. About 20 minutes later the group scaled out 2 to 3 to 4 servers within a minute, then scaled back to 2 after the load stopped |
| Database restore | Snapshot `notes-snap-1` restored to a new instance. All 3 test notes were present |
| Alerting | CloudWatch alarm email received during testing |
| CI | GitHub Actions: Success |

See `INCIDENT_REPORT.md` for details. Screenshots are in `/screenshots`.

## Known limitations
- One NAT gateway and a single-AZ database to save cost (not highly available)
- HTTP only (no domain or HTTPS certificate)
- Scaling target lowered to 15% CPU for the test, because one laptop cannot generate much load
- Terraform state is stored locally; production would use S3 with locking
- No login on the app

## Cost
Ran for about 8 hours using AWS credits, then destroyed. Cleanup was verified: no NAT gateway, load balancer, database, snapshot or Elastic IP remained.