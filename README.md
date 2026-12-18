# Secure Containerised Application Delivery and Recovery Platform

## Overview

An independent DevOps engineering project focused on designing, securing and automating the delivery of a containerised ecommerce application on AWS.

The architecture applies the principles of the AWS Well Architected Framework, with particular emphasis on security, operational excellence, recoverability and cost efficiency.

## Business Problem

Traditional application deployments can introduce configuration drift, dependency conflicts, unreliable releases, security vulnerabilities and inadequate data recovery procedures.

This project addresses these challenges through reproducible container images, automated delivery, persistent storage, infrastructure security and tested recovery procedures.

## Commercial Inspiration

Inspired by Freelancer Project 40522033: Docker Specialist for Application Deployment.

Source: https://www.freelancer.com/projects/docker/docker-specialist-for-application

The original requirements have been adapted to an AWS environment. This is an independent portfolio simulation, not a paid client engagement.

## Proposed Architecture

- React frontend served through Nginx
- Python FastAPI backend
- Containerised PostgreSQL database
- Docker Engine and Docker Compose
- GitHub Actions for CI/CD
- Trivy for vulnerability scanning
- Amazon ECR for container image storage
- Amazon EC2 for application hosting
- Amazon EBS for persistent storage
- Amazon S3 for independent backups
- AWS IAM and OIDC for access management
- AWS Systems Manager for administration and deployment
- Parameter Store for encrypted secrets
- Amazon CloudWatch for monitoring

## Infrastructure

| Component | Configuration |
|---|---|
| AWS Region | eu-west-2 |
| EC2 Instance | m7i-flex.large |
| Operating System | Ubuntu Server 24.04 LTS |
| Compute | 2 vCPU |
| Memory | 8 GiB |
| Storage | 30 GiB encrypted gp3 |
| Database | PostgreSQL |
| Project Budget | $20 USD |

## Engineering Objectives

- Reproducible application deployment
- Secure container networking
- Multi stage image builds and optimisation
- Persistent data protection
- Automated application testing and security scanning
- Versioned releases and controlled rollback
- Database backup and restoration
- Infrastructure monitoring and troubleshooting
- Measurable performance and cost efficiency

## Architecture Limitations

The application and database share a single EC2 host. The architecture is designed for recoverability rather than high availability.

The initial compute capacity will be evaluated through resource utilisation and application performance testing.

## Project Status

Under active development. Implementation results and engineering evidence will be published upon completion.

## Application Source Attribution

The application source code originates from
https://github.com/matheusf8/e-commerce
by Matheus Franco, under the MIT licence.

My independent engineering contribution focuses on
Docker image optimisation, container security, CI/CD,
AWS infrastructure, monitoring, backup and recovery.

See docs/source-provenance.md for source traceability.

## Author

Raphael Esowe

Cloud and DevOps Engineering Portfolio