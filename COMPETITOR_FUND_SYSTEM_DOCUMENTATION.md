# Competitor Fund Intelligence System Documentation

## System Overview

The Competitor Fund Intelligence System is an automated monitoring and reporting tool that tracks competitor hedge funds, their investors, and related news. It leverages the With Intelligence API to gather data and sends regular reports via email.

## Key Features

1. **Fund Data Monitoring**
   - Tracks AUM, performance, and other metrics for competitor funds
   - Detects and reports changes in fund data
   - Generates weekly summary reports

2. **Investor Intelligence**
   - Maps relationships between investors and funds
   - Tracks investor movements between competitor funds
   - Analyzes investor preferences and patterns

3. **News Monitoring**
   - Monitors news articles related to competitor funds
   - Sends alerts when new articles are published
   - Provides article summaries and links

4. **Automated Reporting**
   - Scheduled weekly reports (Mondays at 9:00 AM)
   - Breaking news alerts (checked every 4 hours)
   - Daily investor data exports (8:00 AM)

## Email Alert System

The system currently sends **two types of email alerts**:

### 1. Weekly Intelligence Report

Sent every Monday at 9:00 AM, this comprehensive report includes:
- Fund changes detected since the last report
- Top competitor funds by AUM
- Links to generated reports on the shared drive
- System status updates

### 2. Breaking News Alerts

Sent whenever new articles about competitor funds are detected (checked every 4 hours), including:
- Article titles, dates, and sources
- Brief article summaries
- Links to full articles
- Fund names associated with each article

## Email Delivery Methods

The system uses two email delivery methods in sequence:

1. **Primary Method**: Outlook Automation via `win32com.client`
   - Corporate-friendly approach that uses the local Outlook client
   - Maintains email security policies and authentication

2. **Fallback Method**: SMTP via Office 365
   - Used if Outlook automation fails
   - Requires SMTP credentials in environment variables

## Generated Reports

The system references the following reports in emails (stored on a shared drive):

1. **Fund Data Report**: `\\shared\competitor_intelligence\fund_data_YYYYMMDD.csv`
   - Contains detailed fund metrics and performance data

2. **Weekly Summary Report**: `\\shared\competitor_intelligence\weekly_report_YYYYMMDD.csv`
   - Summarizes key changes and highlights from the week

3. **Investor Analysis**: `\\shared\competitor_intelligence\investor_analysis_YYYYMMDD.xlsx`
   - Maps investors to funds and includes AUM data

## Current Limitations

**Investor Names in Emails**: The current email templates do not include specific investor names in the body. The emails reference the investor analysis report where this information can be found, but do not list individual investors directly in the email content.

## Configuration

All sensitive configuration is stored in environment variables:

```
WI_EMAIL=your_email@example.com
WI_PASSWORD=your_password
WI_X_TOKEN=your_token
WI_X_API_KEY=your_api_key
WI_WEBSITE=https://example.com
SMTP_SERVER=smtp.office365.com
SMTP_PORT=587
SENDER_EMAIL=bwilzbach@cannaellc.com
SENDER_PASSWORD=Welcome5!
RECIPIENT_EMAILS=bwilzbach@cannaellc.com
```

## Command Line Usage

The system can be run with the following command line arguments:

- `--schedule`: Run the system with automated scheduling
- `--news`: Run a one-time news check
- `--weekly`: Generate a weekly report
- `--test-email`: Send a test email to verify email functionality

## Code Structure

### Main Components

1. **API Integration**
   - Authentication and token management
   - Fund data retrieval
   - Investor data retrieval
   - News article retrieval

2. **Data Processing**
   - Fund data analysis
   - Investor relationship mapping
   - News article processing

3. **Reporting**
   - CSV and Excel report generation
   - Email formatting and delivery
   - Status monitoring and logging

4. **Scheduling**
   - Automated task scheduling
   - Error handling and retry logic

## Enhancement Opportunities

1. **Investor Names in Emails**: The email templates could be enhanced to include a section with key investor movements or a list of top investors from the analysis.

2. **Interactive Reports**: Convert static reports to interactive dashboards or web-based reports.

3. **Advanced Analytics**: Implement predictive analytics for investor movements and fund performance.

4. **Custom Alerts**: Allow configuration of custom alert thresholds and notification preferences.
