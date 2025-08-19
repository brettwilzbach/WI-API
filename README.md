# Competitor Fund Investors Tool

A Python tool that uses the With Intelligence API to pull known investors (including AUM and location) from 21 competitor hedge funds and provides automated weekly email reporting.

## Features

- **API Integration**: Securely connects to With Intelligence API to fetch investor data
- **Multi-Fund Querying**: Queries 21 competitor funds including 400 Capital, Ellington, Libremax, etc.
- **Advanced Filtering**: Filter investors by AUM, location, keywords, and investment preferences
- **Weekly Email Scheduling**: Automated weekly reports sent via email
- **CSV Export**: Export results to CSV with fund_id, investor_name, aum, location

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Credentials**:
   - Copy `secrets.env.template` to `secrets.env`
   - Fill in your With Intelligence API credentials
   - Configure email settings for weekly reports

3. **Email Configuration**:
   - For Gmail: Enable 2FA and create an App Password
   - Update `SENDER_EMAIL`, `SENDER_PASSWORD`, and `RECIPIENT_EMAILS` in your `.env` file

## Usage

### Basic Export (One-time)
```bash
python CompetitorFundInvestors.py
```

### Run Weekly Report (One-time)
```bash
python CompetitorFundInvestors.py --weekly
```

### Start Weekly Scheduler
```bash
python CompetitorFundInvestors.py --schedule
```
This will run continuously and send reports every Monday at 9:00 AM.

## Filtering Options

The tool supports advanced filtering through the `preferences` parameter:

```python
preferences = {
    'min_aum': 50000000,  # $50M minimum AUM
    'locations': ['New York', 'London', 'Connecticut'],
    'exclude_keywords': ['pension', 'endowment', 'sovereign'],
    'structured_credit': True,  # Future enhancement
    'emerging_manager': True    # Future enhancement
}
```

## Competitor Funds Tracked

- 400 Capital (18240)
- Ellington (22465)
- Libremax (20301)
- Altum (21613)
- Marathon (19731)
- Shrewsbury (35285)
- Axonic (20322)
- Seer (21587)
- One William Street (22484)
- Hudson Cove (36149)
- Beach Point (541904)
- Silver Point (10208)
- Mill Hill (35596)
- Waterfall (14639)
- Third Point (54593)
- Napier Park (21267)
- Deer Park (34780)
- Prime (52135)
- Magnetar (82971)
- Bramshill (45660)
- Vardero (20321)

## Output Format

The CSV output includes:
- `fund_id`: Unique identifier for the competitor fund
- `investor_name`: Name of the investing entity
- `aum`: Assets under management
- `location`: Geographic location of the investor

## Security Notes

- Never commit your `.env` file to version control
- Use App Passwords for Gmail integration
- Store API credentials securely
- The tool loads credentials from a custom path for additional security

## Future Enhancements

- Enhanced filtering for structured credit exposure
- Emerging manager interest detection
- Additional investment preference filters
- Real-time notifications for new investors
- Dashboard integration
