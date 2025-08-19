# CURL Examples for With Intelligence Support
## Demonstrating 403 Forbidden Errors on Investor Endpoints

### Authentication (Working)
```bash
# Step 1: Login and get API key (THIS WORKS)
curl -X POST "https://api-pam.pageant.digital/api/v1/login" \
  -H "X-Token: YOUR_X_TOKEN" \
  -H "website: YOUR_WEBSITE" \
  -d "username=YOUR_EMAIL&password=YOUR_PASSWORD"

# Response: {"api_key": "some_api_key_here"}
```

### Fund Data (Working)
```bash
# Step 2: Get fund info (THIS WORKS)
curl -X GET "https://api-pam.pageant.digital/api/v1/funds/18240" \
  -H "X-Token: YOUR_X_TOKEN" \
  -H "X-API-Key: YOUR_X_API_KEY" \
  -H "website: YOUR_WEBSITE" \
  -H "Authorization: Bearer YOUR_API_KEY_FROM_LOGIN"

# Response: Full fund data including name, AUM, etc.
```

### Investor Endpoints (FAILING - 403 Forbidden)

#### 1. Fund-Specific Investors Endpoint
```bash
# THIS RETURNS 403 FORBIDDEN
curl -X GET "https://api-pam.pageant.digital/api/v1/funds/18240/investors" \
  -H "X-Token: YOUR_X_TOKEN" \
  -H "X-API-Key: YOUR_X_API_KEY" \
  -H "website: YOUR_WEBSITE" \
  -H "Authorization: Bearer YOUR_API_KEY_FROM_LOGIN"

# Expected Response: 403 Forbidden - No access
```

#### 2. General Institutional Investors Endpoint
```bash
# THIS ALSO RETURNS 403 FORBIDDEN
curl -X GET "https://api-pam.pageant.digital/api/v1/Institutional_Investors" \
  -H "X-Token: YOUR_X_TOKEN" \
  -H "X-API-Key: YOUR_X_API_KEY" \
  -H "website: YOUR_WEBSITE" \
  -H "Authorization: Bearer YOUR_API_KEY_FROM_LOGIN"

# Expected Response: 403 Forbidden - No access
```

#### 3. Alternative Investor Endpoints (All Failing)
```bash
# All of these return 403 Forbidden:

curl -X GET "https://api-pam.pageant.digital/api/v1/investors" \
  -H "X-Token: YOUR_X_TOKEN" \
  -H "X-API-Key: YOUR_X_API_KEY" \
  -H "website: YOUR_WEBSITE" \
  -H "Authorization: Bearer YOUR_API_KEY_FROM_LOGIN"

curl -X GET "https://api-pam.pageant.digital/api/v1/funds/18240/shareholders" \
  -H "X-Token: YOUR_X_TOKEN" \
  -H "X-API-Key: YOUR_X_API_KEY" \
  -H "website: YOUR_WEBSITE" \
  -H "Authorization: Bearer YOUR_API_KEY_FROM_LOGIN"

curl -X GET "https://api-pam.pageant.digital/api/v1/funds/18240/allocators" \
  -H "X-Token: YOUR_X_TOKEN" \
  -H "X-API-Key: YOUR_X_API_KEY" \
  -H "website: YOUR_WEBSITE" \
  -H "Authorization: Bearer YOUR_API_KEY_FROM_LOGIN"
```

## Test Fund IDs We're Using
- **18240**: 400 Capital Credit Opportunities Fund
- **22465**: Ellington Credit Opportunities Fund Ltd
- **20301**: LibreMax Partners LP
- **21234**: Altum Credit Master Fund Ltd

## What We Need Access To
We need the ability to retrieve known investors for these competitor funds, including:
- Investor names
- Investment amounts (AUM)
- Investor locations
- Investment dates
- Investor types (pension, endowment, etc.)

## Current API Access Level
- ✅ **Fund data**: Full access (names, AUM, strategies, contacts)
- ❌ **Investor data**: 403 Forbidden on all investor endpoints
- ❌ **Article data**: Limited/no access

Please upgrade our API access to include investor data endpoints.
