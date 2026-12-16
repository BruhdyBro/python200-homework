# Assignment 8 Project - Broudy Negron

## Part A - Supabase Setup

### Setup Confirmation

The project was succesfully set up. Both tables were succesfully created, and RLS is disabled.

*Note: Finding the Supabase API Key was not as the instructions stated. Instead it was found under Legacy API Keys where it will be retired early 2027.*

<hr>
<br>

## Part B - Cloud Cost Analysis

All prices listed are in USD.

### Scenario A: Lightweight Compute

* A Linux-based t3.micro EC2 instance with 2 vCPU (1 vCPU option was no longer available) and 1 GB Ram, at on-demand pricing for 160 hours/month turns out to be around $1.66/month

### Scenario B: Heavy Analytics Workload

* A Linux-based p3.2xlarge EC2 instance with 8 vCPU and 61GB Ram running 24/7 for 730 hours/month turns out to be around $2,233.80/month
* A db.m5.large RDS for a PostgreSQL Database turns out to be around $323.03/month
* An S3 Standard for 1TB turns out to be around $23.55/month

The total price of these adds up to $2,580.38/month.

### Summary

After making both basic scenarios, the numbers are not surprising. The whole goal is to have lower initial costs and easier maintenance. Scenario A is slightly more surprising, as it's less than $2 a month, however the costs for Scenario B is closer to what I envisioned being over $2,500 a month.

What I found interesting was how many differnt options there are for things. For the databases alone, it has over 6 different RDS integrations for different types of databases like SQL Server, Db2, MySQl, MariaDB, etc.

The two scenarios almost are completely incomparable in price and scale. The GPU instance makes it significantly more expensive. However, if it's necessary then it's price could be worth paying for. Heavily using the GPU for all those hours each month would be the only way to say it is worth it. Otherwise it could be too expensive.

<hr>
<br>

## Video

The link to the video is [here](https://www.youtube.com/watch?v=m5zZo1n6ipA)