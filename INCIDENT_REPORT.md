# Incident Report: Simulated Server Failure

**Date:** 6 December 2026 | **Region:** ap-south-1 | **Type:** Planned failure test

## Summary
One of two application servers was terminated on purpose. The app stayed available and Auto Scaling replaced the server automatically. Recovery took about 3 minutes with no downtime seen.

## Timeline (IST)
| Time | Event |
|---|---|
| ~10:16 | Two healthy servers confirmed, one in ap-south-1a, one in ap-south-1b |
| ~10:18 | Server `i-00fd80dd50bec7c65` (1a) terminated |
| ~10:18 | App still returned HTTP 200, served by the 1b server |
| ~10:21 | Replacement server launched and 2 servers `InService` |

## Impact
None observed. HTTP 200 was returned during the failure. The ALB stopped sending traffic to the failed target.

## Root cause
Deliberate termination of an EC2 instance.

## Detection and recovery
- ALB health checks (`/health`) marked the target unhealthy
- The Auto Scaling group (health check type ELB) launched a replacement from the launch template
- CloudWatch alarm `notes-unhealthy-hosts` and the alert email gave notification

## What worked
- Two Availability Zones kept a healthy server running
- No manual action was needed to recover

## Improvements
- Add HTTPS and a custom domain
- Add a second NAT gateway and a Multi-AZ database
- Add alarm on ASG replacement events
- Reduce recovery time with a pre-baked AMI instead of installing packages at boot

## Related tests
- **Load:** scaled from 2 to 4 servers, then back to 2 after the load stopped
- **Database restore:** snapshot restored, all 3 notes present